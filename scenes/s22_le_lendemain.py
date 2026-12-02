"""SCÈNE 22 « Le lendemain » (28:38 -> 29:48 dans la structure ; fiche story/structure.md §4 sc. 22) — #général en plein jour,
plein de monde (les PNJ en papier sont revenus, avec leurs pseudos). Humour et chaleur, vannes du tac au tac.

  A. Debout dans #général : #best-of a été supprimé (insert : des trous dans la liste des salons) ; silence (un grillon) ;
     Ink a fait une sauvegarde (la cassette flotte dans sa psychokinésie) ; « Ink, je t'aime » : Darky court l'embrasser,
     Ink le fige en l'air (« Me touche pas. ») et le repousse d'une poussée psychique (le seul contact de la scène, poids
     « moyen ») ; /role Erzo Staff (barre de commande, notification, onde bleue) ; « C'est pour combien de secondes ? » ;
     Hanane crée le nouveau #bienvenue et écrit le premier message (insert : les réactions filent jusqu'à 1 024).
  C. Le canapé, devant la télé (vue de dos, comme à la sc. 3) : le best-of restauré ; Erzo… quatre secondes (minuteur à
     l'écran) ; « QUATRE SECONDES ?! J'AI SAUVÉ LE SERVEUR !!! » ; « Tout ça pour ça. » ; « la vidéo était très bien ».
  D. Ink est assis à l'envers, face à tout le monde : « Tu regardes la télé, toi ? De face ? » / « Les logs sont calmes. » ;
     le lien nitro (l'insert du téléphone de la sc. 3) ; « SASAKI NON !!! » ; « …Je l'ai signalé. » ; « BORDEL SAS… …Bien
     joué, gamin. »
  E. Dernier plan : la bande au complet, de dos, devant la télé (Ink s'est retourné) : « Enfin. Tranquille. » … et à la télé,
     Erzo, toujours quatre secondes.

  python3 -I scenes/s22_le_lendemain.py            construit, mixe, rend out/film/s22.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s22_le_lendemain.py build      construction + timeline + crédits seulement (+ mesures de rythme)
  python3 -I scenes/s22_le_lendemain.py png [f …]  images de contrôle + planche-contact

Musique : « Careless Summer » (Eric Matyas, Soundimage) puis, sur le dernier plan, la reprise de « Chillin' With My Friends »
(la musique de la sc. 3), fondu enchaîné d'une seconde ; à la télé, le jingle du best-of « Deliciously Sour » (Matthew Pablo,
CC-BY 3.0) comme à la sc. 3.
"""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import backdrop  # noqa: F401  À IMPORTER EN PREMIER : sinon decor_ecole s'enregistre par-dessus les décors intérieurs
from engine import kit, ui, decor_interieurs as di
from engine import s22_lendemain as sl
from engine import s03_bestof as sb      # noqa: F401  (insert 's03_tel' : le téléphone de Sasaki, rappel de la sc. 3)
from engine.gfx import W, H
from engine.director import FPS

# consigne : « rapide pour les combats, PAS rapide pour les dialogues » -> chaque réplique reste plus longtemps, puis respire 0,5 s
kit.TEMPO_DIALOGUE = 1.3
kit.PAUSE_DIALOGUE = 15


def dd(texte, extra=0):
    """durée d'un plan qui porte la réplique `texte` (affichage + respiration + extra) : la caméra pousse jusqu'au bout"""
    return kit.duree_lecture(texte) + kit.PAUSE_DIALOGUE + int(extra)

NOM = 's22'
WORK = os.path.join(ROOT, 'work', 's22')
MUS_A = 'assets/music/libres/09_epilogue_joyeux/careless_summer.mp3'
MUS_B = 'assets/music/libres/02_soiree_potes/chillin_with_my_friends.mp3'
JINGLE_SRC = 'assets/music/libres/02_soiree_potes/deliciously_sour.mp3'
JINGLE = 'work/s22/deliciously_sour_48k.wav'
N_MAX = 2800                               # durée réelle = fin du dernier plan (calculée)
GRADE = dict(kit.GRADE_BG, mul=(0.80, 0.78, 0.80), con=1.36, sat=1.06)      # plein jour : riche, pas brûlé, pas violet
CYAN = (255, 236, 90)                      # BGR : psychokinésie d'Ink
BLEU_STAFF = (255, 160, 58)                # BGR '#3aa0ff'

# A. #général, debout (vue 'general', d = 0) : Ink de dos « à ses logs », à droite
XA = dict(ashura=-190.0, luna=-135.0, hanane=-80.0, erzo=-25.0, evan=30.0, sasaki=85.0, darky=140.0, ink=232.0)
FA = dict(ashura=1, luna=1, hanane=1, erzo=1, evan=-1, sasaki=-1, darky=-1, ink=-1)
PA = dict(ashura='bras_croises', luna='neutre_bras_croises', hanane='neutre_poings_sur_hanches', erzo='neutre_3_4_calme',
          evan='neutre_profil', sasaki='neutre_profil', darky='bras_ballants', ink='de_dos')
# C-E. le canapé : vue 'tele' = depuis derrière le canapé (de dos, y 13) ; vue 'general' = contrechamp depuis la télé (x opposé)
XT = dict(luna=-72.0, hanane=-48.0, darky=-24.0, sasaki=0.0, erzo=24.0, evan=48.0, ink=72.0)
Y_INK = 22.0                               # Ink à genoux sur l'assise, tourné vers la bande (sa tête dépasse du dossier)
DOS = dict(luna='de_dos', hanane='de_dos', darky='de_dos', sasaki='de_dos_debout', erzo='de_dos', evan='de_dos', ink='de_dos')
FACE_G = dict(luna='bras_croises_face_neutre', hanane='de_face_poings_sur_hanches', darky='neutre_face_camera',
              sasaki='de_face_neutre', erzo='de_face_determine', evan='neutre_de_face', ink='de_dos')
# PNJ en papier (x, d, hauteur, couleur, pseudo, forme, regard) — #général, hors des meubles (canapé x ±84 d 46,
# fauteuil x ≈ -220 d 74, table du gâteau x ≈ 228 d 70)
PNJ_A = [(-455.0, 128.0, 30.0, '#9ab0d8', 'Kévin', 0, 1), (-405.0, 116.0, 29.0, '#e8a0b0', 'Inès', 2, 1),
         (-345.0, 132.0, 31.0, '#8fd0d8', 'Rayan', 3, 1), (-296.0, 112.0, 28.0, '#f4b6c2', 'Mélo', 2, 1),
         (-135.0, 128.0, 29.0, '#e0b890', 'Nina', 0, 1), (112.0, 118.0, 30.0, '#a8d8a0', 'Yanis', 1, -1),
         (158.0, 130.0, 28.0, '#f0c890', 'Lola', 2, -1), (292.0, 114.0, 31.0, '#c0a8e0', 'Tom', 0, -1),
         (345.0, 130.0, 29.0, '#9ab0d8', 'Jade', 2, -1), (398.0, 112.0, 30.0, '#f4b6c2', 'Hugo', 3, -1),
         (452.0, 126.0, 28.0, '#a8d8a0', 'Zoé', 2, -1),
         (-330.0, 30.0, 30.0, '#f0c890', 'Sam', 3, 1), (-272.0, 20.0, 29.0, '#8fd0d8', 'Lina', 2, 1),
         (330.0, 24.0, 30.0, '#e8a0b0', 'Enzo', 0, -1), (392.0, 34.0, 29.0, '#c0a8e0', 'Maëlys', 2, -1)]
# vue 'tele' : PNJ assis par terre de dos sur les côtés de la télé, d'autres debout au fond, de profil
PNJ_T = [(-150.0, 40.0, 30.0, '#9ab0d8', 'Kévin', 0, 1, True, True), (-118.0, 62.0, 29.0, '#e8a0b0', 'Inès', 2, 1, True, True),
         (112.0, 58.0, 30.0, '#a8d8a0', 'Yanis', 1, -1, True, True), (146.0, 38.0, 28.0, '#f0c890', 'Lola', 2, -1, True, True),
         (-178.0, 96.0, 31.0, '#c0a8e0', 'Tom', 0, 1, False, False), (176.0, 96.0, 29.0, '#f4b6c2', 'Mélo', 3, -1, False, False),
         (-205.0, 20.0, 30.0, '#8fd0d8', 'Rayan', 3, 1, True, False), (200.0, 22.0, 29.0, '#e0b890', 'Nina', 0, -1, True, False)]


def build():
    cartes = sl.cartes_tele()
    os.makedirs(WORK, exist_ok=True)
    if not os.path.exists(os.path.join(ROOT, JINGLE)):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(ROOT, JINGLE_SRC), '-ar', '48000', '-ac', '2',
                        os.path.join(ROOT, JINGLE)], check=True)
    D, S = kit.scene(images=N_MAX, vue=di.bg('general', 'jour'), lumiere='jour')
    D.bg['grade'] = dict(GRADE)
    A = {k: kit.acteur(D, k, XA[k], face=FA[k], pose=PA[k]) for k in XA}
    AS, L, HN, K, E, SK, DK, I = (A[k] for k in ('ashura', 'luna', 'hanane', 'erzo', 'evan', 'sasaki', 'darky', 'ink'))
    EA = kit.acteur(D, 'evan_alt', XA['evan'], face=-1, pose='sourire_malicieux'); EA.visible = False
    KA = kit.acteur(D, 'erzo_alt', XA['erzo'], face=-1, pose='crie_et_pointe'); KA.visible = False
    st = dict(vue='general', mode='debout', tv=False, rires=[], sauts=[], prog=[(0, 'eteint')], cassette=None,
              cles=[(0, 0.0)], f_e1=None, ink_face=True)

    # ------------------------------------------------------------------ outils
    def snd(nom, vol=1.0, **kw):
        return kit.sfx(D, nom, vol, **kw)

    def mus(f, db):
        st['cles'].append((int(f), float(db)))

    def jingle(start_s, dur_s, vol=0.5, fi=0.05, fo=0.3):
        e = D.sfx(JINGLE, vol, start=start_s, dur=dur_s, fi=fi, fo=fo, pan=0.0)
        e['tag'] = 'tele'
        return e

    def tv(contenu, f=None):
        st['prog'].append((D.f if f is None else int(f), contenu))
        st['prog'].sort(key=lambda q: q[0])

    def rires(n, d0=0):
        st['rires'].append((D.f + d0, D.f + d0 + n))

    def sauts(n, d0=0):
        st['sauts'].append((D.f + d0, D.f + d0 + n))

    def habille():
        """effets du décor à reposer après chaque coupe (les coupes du kit arrêtent les effets du plan précédent)"""
        z_plan = D.kit['tl']['coupes'][-1]['z'] if D.kit['tl']['coupes'] else 4.0
        if st['vue'] == 'general':
            if z_plan <= 9.0:                     # en gros plan, les PNJ du fond feraient des taches floues énormes
                for (x, d, h, col, nom, forme, face) in PNJ_A:
                    D.fx('s22_pnj', 900, 'under', x=x, d=d, h=h, col=col, nom=nom, forme=forme, face=face, f0=D.f,
                         rires=st['rires'], sauts=st['sauts'])
            if st['tv']:
                D.fx('s22_tele', 900, 'under', f0=D.f, prog=st['prog'], vue='general', lueur=0.40)
        else:
            for (x, d, h, col, nom, forme, face, dos, assis) in PNJ_T:
                D.fx('s22_pnj', 900, 'under', x=x, d=d, h=h, col=col, nom=nom, forme=forme, face=face, f0=D.f, dos=dos,
                     assis=assis, vue='tele', rires=st['rires'], sauts=st['sauts'], pseudo=z_plan <= 6.0)
            di.premier_plan(D, 900, 'tele', 'jour', objets=[('canape_dos', 0.0, -14.0)])
            D.fx('s22_tele', 900, 'under', f0=D.f, prog=st['prog'], vue='tele', lueur=1.0)
        if st['cassette'] is not None:
            D.fx('s22_cassette', 900, 'over', f0=D.f, kf=st['cassette'], w=9.0, aura=1.0)

    def coupe(fn, *args, **kw):
        r = fn(D, *args, **kw)
        habille()
        return r

    def insert(label, n):
        kit._coupe(D, 'insert', label, D.cam.cx, D.cam.cy, D.cam.z, 30.0, n, False, 1.0)

    def montre(*acts):
        for a in (AS, L, HN, K, E, SK, DK, I, EA, KA):
            a.visible = a in acts

    def vue_general_debout():
        if st['vue'] != 'general':
            kit.decor(D, di.bg('general', 'jour')); D.bg['grade'] = dict(GRADE)
            st['vue'] = 'general'

    def vue_canape_general():
        """contrechamp depuis la télé : la bande sur le canapé, face caméra (x opposé à la vue de dos), en avant du canapé
        (d 0, y 13 : on les cadre au-dessus des genoux) ; Ashura debout à côté"""
        if st['vue'] != 'general':
            kit.decor(D, di.bg('general', 'jour')); D.bg['grade'] = dict(GRADE)
        st['vue'] = 'general'; st['mode'] = 'canape'
        for k, x in XT.items():
            a = A[k]; a.x = -x; a.y = 13.0; a.d = 0.0; a.face = 1; a.pose(FACE_G[k])
        I.pose('de_dos' if st['ink_face'] else 'face_camera')
        if st['ink_face']: I.y = Y_INK
        AS.x = -104.0; AS.y = 0.0; AS.d = 0.0; AS.face = 1; AS.pose('face_camera')
        montre(AS, L, HN, K, E, SK, DK, I)

    def vue_tele():
        kit.decor(D, di.bg('tele', 'jour')); D.bg['grade'] = dict(GRADE)
        st['vue'] = 'tele'; st['mode'] = 'canape'
        D.decals = ()
        for k, x in XT.items():
            a = A[k]; a.x = x; a.y = 13.0; a.d = 0.0; a.face = 1; a.pose(DOS[k])
        if st['ink_face']: I.pose('face_camera'); I.y = Y_INK       # à genoux sur l'assise, à l'envers : face à tout le monde
        AS.x = 106.0; AS.y = 0.0; AS.d = 6.0; AS.face = 1; AS.pose('dos_tourne')
        montre(AS, L, HN, K, E, SK, DK, I)

    def plan_tele(z=4.6, cx=-2.0, cy=44.0, duree=60, pousse=1.04, label='télé'):
        r = kit._coupe(D, 'large', label, cx, cy, z, 30.0, duree, True, pousse)
        habille()
        return r

    def tele_plein(n, label):
        """insert plein cadre sur l'écran de la télé (lisible : le minuteur d'Erzo), même programme que la télé du décor"""
        insert(label, n)
        D.ui('s22_tele_plein', n, f0=D.f, prog=st['prog'], pousse=0.0011)

    def alt(base, alt_a, on, pose=None):
        if on:
            alt_a.x, alt_a.y, alt_a.d, alt_a.face = base.x, base.y, base.d, base.face
            alt_a.visible = True; base.visible = False
            if pose: alt_a.pose(pose)
        else:
            alt_a.visible = False; base.visible = True

    # ------------------------------------------------------------------ la scène
    def main():
        snd('ambiance/foule/murmure_foule_interieur_01', 0.32, dur=N_MAX / FPS, fi=0.4, fo=0.8)
        snd('ambiance/matin/oiseaux_reveil_01', 0.10, dur=22.0, fi=0.5, fo=2.0)

        # ============ A1. établissement : #général en plein jour, plein de monde, MEMBRES : 1 024
        coupe(kit.plan_large, 22.0, z=3.75, pieds=0.86, duree=54, pousse=1.07, label='A1 établissement : #général plein jour, plein de monde')
        rires(50)
        S.members(sl.nombre(1024), dur=48)
        yield 48

        # ============ A2. insert : la liste des salons, #best-of supprimé
        insert('A2 insert : les salons, #best-of supprimé', 46)
        D.ui('s22_discord', 46, mode='salons', pousse=0.0016, foc=(1186.0, 420.0))
        snd('tech/clavier/souris_clic_01', 0.5, f=D.f + 15)
        yield 5
        snd('tech/bips/erreur_instrument_01', 0.35)
        n = kit.replique(D, 'darky', '#best-of… il a été supprimé.', pose='bras_ballants')
        yield 41
        # A3. Darky, gros plan, abattu
        coupe(kit.gros_plan, DK, duree=max(30, n - 41), label='A3 Darky abattu')
        yield n - 41

        # ============ A4. silence (un grillon), la bande tête basse
        for a, p in ((AS, 'regard_baisse'), (L, 'tete_baissee_yeux_fermes'), (HN, 'yeux_fermes'), (K, 'tete_baissee_triste'),
                     (E, 'regarde_en_bas'), (SK, 'honteux_tete_basse')):
            a.pose(p)
        L.face = 1
        coupe(kit.plan_groupe, AS, L, HN, K, E, SK, DK, duree=27, pieds=0.84, label='A4 silence')
        snd('ambiance/nuit/grillon_seul_01', 0.6, dur=1.2, fo=0.3)
        mus(D.f - 2, 0.0); mus(D.f + 4, -16.0); mus(D.f + 26, -16.0); mus(D.f + 34, 0.0)
        yield 27

        # ============ A5. Ink se retourne : la sauvegarde
        I.face = -1
        coupe(kit.gros_plan, I, taille=1.0, duree=dd("J'avais fait une sauvegarde."), label='A5 Ink : la sauvegarde')
        n = kit.replique(D, 'ink', "J'avais fait une sauvegarde.", geste='se_retourne_depuis_le_dos', fps=12)
        yield 13
        I.pose('main_tendue_psychokinese')
        hx = I.x - 14.0                                    # la paume (il regarde à gauche)
        st['cassette'] = [(D.f, hx - 1.0, 19.0, 0.0), (D.f + 14, hx - 3.0, 29.0, -8.0), (D.f + 80, hx - 3.0, 29.0, -4.0)]
        D.fx('s22_cassette', 900, 'over', f0=D.f, kf=st['cassette'], w=9.0, aura=1.0)
        D.fx('ring', 10, 'over', x=hx, y=21.0, r0=2, r1=14, color=CYAN, width=2.0, alpha=0.8)
        D.fx('sparks', 14, x=hx, y=22.0, n=10, speed=2.5, scheme='cyan', spread=360)
        snd('puissance/teleportation/magie_resonance_01', 0.55, at=I)
        yield n - 13

        # ============ A6. Darky : …Ink, je t'aime.
        DK.face = 1
        coupe(kit.gros_plan, DK, duree=dd("…Ink, je t'aime.", 2), label='A6 Darky ému')
        yield 2
        yield kit.replique(D, 'darky', "…Ink, je t'aime.", pose='surprise_main_tendue', apres='bras_ouverts_exaspere')

        # ============ A7. il court l'embrasser ; Ink le fige (« Me touche pas. ») puis le repousse
        DK.pose('bras_ouverts_exaspere')
        x0, x1, _, _ = kit.bbox(DK); ix0, ix1, _, _ = kit.bbox(I)
        cible = DK.x + (ix0 - 9.0) - x1                    # ses mains s'arrêtent à 9 unités de la paume d'Ink
        coupe(kit.plan_a_deux, DK, I, remplir=0.66, duree=dd('Me touche pas.', 14), label='A7 Darky court, Ink le fige')
        DK.play('court', fps=16, loop='loop')
        snd('combat/pas/course_02', 0.45, at=DK, dur=0.5, fo=0.15)
        snd('combat/whoosh/whoosh_rapide_02', 0.4, at=DK)
        D.go(D.move(DK, x=cible, dur=7, e='out'))
        yield 7
        # la prise psychique : Darky reste en l'air, bras ouverts, contour cyan
        DK.pose('bras_ouverts_exaspere')
        I.pose('main_tendue_psychokinese')
        S.rim(DK, color='#9ff8ff', amt=0.95, light=None, halo=0.55, keep_outline=True)
        DK.jit = 1.2
        D.go(D.move(DK, dy=6.0, dur=8, e='out'))
        D.fx('ring', 10, 'over', x=DK.x, y=22.0, r0=6, r1=24, color=CYAN, width=2.5, alpha=0.8)
        D.fx('sparks', 22, x=DK.x, y=24.0, n=14, speed=2.0, scheme='cyan', spread=360, g=0.0)
        snd('puissance/teleportation/magie_resonance_02', 0.6, at=DK)
        yield 3
        n = kit.replique(D, 'ink', 'Me touche pas.', pose='main_tendue_psychokinese')
        for k in range(0, n, 9):                            # la prise vibre (anneaux cyan)
            D.fx('ring', 9, 'over', delay=k, x=DK.x, y=27.0, r0=10, r1=26, color=CYAN, width=1.8, alpha=0.45)
        yield n - 4
        # la poussée : anticipation (paume armée) -> contact -> arrêt 4 im. -> projection 1 H vers la gauche
        I.play('poussee_psychique', fps=10, loop='once')
        snd('combat/whoosh/whoosh_moyen_03', 0.6, at=I)
        yield 3
        bx0, bx1, by0, by1 = kit.bbox(DK)
        cxh, cyh = bx1 - 1.0, DK.y + 22.0
        kit.impact(D, I, DK, 3, 'poussée psychique d\'Ink : Darky projeté (moyen)')
        snd('puissance/vent/souffle_bref_02', 0.9, at=DK)
        snd('combat/coups/claque_03', 0.8, at=DK, coup=3)
        S.rim(DK, None); DK.jit = 0.0
        DK.play('projete', fps=10, loop='once')
        DK.flash(2, 0.8)
        D.fx('hit', 5, x=cxh, y=cyh, r=18, scheme='cyan', ang=180, streaks=8)
        D.fx('ring', 8, x=cxh, y=cyh, r0=4, r1=30, color=CYAN, width=3.0, alpha=0.9)
        D.fx('sparks', 14, x=cxh, y=cyh, n=12, speed=5, scheme='cyan', ang=180, spread=70)
        D.cam.shake(30, 5)
        yield from D.hitstop(4)
        # la conséquence, suivie dans un plan plus large : il glisse sur les fesses jusqu'aux pieds de Sasaki
        coupe(kit.plan_groupe, E, SK, DK, I, duree=50, pieds=0.84, label='A7b Darky projeté, glisse')
        D.go(D.move(DK, dx=-38.0, y=0.0, dur=6, e='out'))
        D.fx('streak', 5, x=DK.x + 10, y=24.0, x2=DK.x - 30, y2=20.0, w=3, scheme='cyan', alpha=0.7)
        yield 6
        DK.pose('assis_par_terre')
        snd('combat/chutes/chute_corps_sol_02', 0.8, at=DK, coup=2)
        snd('combat/chutes/glissade_legere_01', 0.6, at=DK)
        D.go(D.move(DK, dx=-16.0, dur=9, e='out'))
        D.fx('puff', 16, x=DK.x + 4, y=2.0, kind='skid', scale=0.6, flip=True)
        D.fx('puff', 22, x=DK.x + 12, y=2.0, kind='dust_m', scale=0.6, vx=0.6, vy=0.4)
        D.cam.shake(10, 4)
        rires(40); SK.pose('oups_main_devant_la_bouche'); E.pose('sur_de_lui_yeux_mi_clos')
        snd('ambiance/rires/gloussements_groupe_01', 0.55, dur=1.8, fo=0.6)
        I.pose('blase')
        yield 26
        st['cassette'] = None

        # ============ A8. Evan : /role Erzo Staff
        E.face = -1; E.pose('neutre_profil'); SK.pose('neutre_profil'); K.pose('neutre_3_4_calme')
        coupe(kit.gros_plan, E, duree=dd('/role Erzo Staff'), label='A8 Evan : /role Erzo Staff')
        D.ui('s22_saisie', 58, cmd='/role Erzo Staff', who='evan', t_type=0, t_send=16, reponse='Erzo a reçu le rôle Staff.', t_rep=3)
        snd('tech/clavier/clavier_rapide_01', 0.45, dur=0.55, fo=0.1)
        n = kit.replique(D, 'evan', '/role Erzo Staff', pose='index_pointe_cool')
        yield 16
        snd('tech/clavier/bouton_interface_03', 0.6)
        yield n - 16

        # ============ A9. Erzo reçoit le rôle : onde bleue, notification
        K.face = 1; K.pose('victoire_poing_leve')
        coupe(kit.gros_plan, K, taille=0.95, duree=26, label='A9 Erzo reçoit le rôle Staff')
        S.notify('erzo', 'a reçu le rôle Staff', role='staff', dur=80)
        snd('tech/notifications/carillon_instrument_01', 0.6)
        snd('puissance/charge/aura_03', 0.5, at=K, dur=1.0, fo=0.4)
        snd('ambiance/foule_reactions/acclamations_ados_01', 0.35, dur=1.4, fo=0.6)
        S.rim(K, color='#9fd0ff', amt=0.9, light=None, halo=0.5, keep_outline=True)
        D.fx('ring', 12, 'under', x=K.x, y=K.y + 1, r0=6, r1=44, flat=0.3, color=BLEU_STAFF, width=3.0)
        D.fx('ring', 9, 'over', x=K.x, y=K.y + 18, r0=8, r1=36, color=(255, 255, 255), width=2.0, alpha=0.7)
        D.fx('sparks', 18, x=K.x, y=K.y + 20, n=16, speed=3.5, scheme='blue', spread=360)
        D.flash(3, color=BLEU_STAFF, alpha=0.18)
        D.cam.shake(10, 5)
        sauts(16)
        yield 24
        S.rim(K, None)

        # ============ A10. …C'est pour combien de secondes ?
        coupe(kit.gros_plan, K, duree=dd("…C'est pour combien de secondes ?"), pousse=1.02, label='A10 Erzo : combien de secondes')
        yield kit.replique(D, 'erzo', "…C'est pour combien de secondes ?", pose='main_a_la_joue_dubitatif')

        # ============ A11. Evan, sourire en coin (muet)
        alt(E, EA, True, 'sourire_malicieux')
        coupe(kit.gros_plan, EA, duree=26, label='A11 Evan sourire malicieux')
        snd('ambiance/rires/gloussements_groupe_01', 0.4, dur=1.0, fo=0.4)
        rires(24)
        yield 24
        alt(E, EA, False)

        # ============ A12. insert : Hanane crée #bienvenue et écrit le premier message
        insert('A12 insert : Hanane crée #bienvenue', 46)
        D.ui('s22_discord', 46, mode='bienvenue', t_new=8, t_type=16, cps=1.5, pousse=0.0010, foc=(1186.0, 520.0))
        snd('tech/clavier/souris_clic_02', 0.6, f=D.f + 6)
        snd('tech/notifications/pop_instrument_01', 0.55, f=D.f + 8)
        snd('tech/clavier/clavier_lent_01', 0.5, f=D.f + 16, dur=0.9, fo=0.1)
        yield 46
        insert('A12b insert : les réactions affluent', 50)
        D.ui('s22_discord', 50, mode='bienvenue', t_new=8, t_type=16, cps=1.5, t_off=46, zoom=1.18, pousse=0.0012, foc=(1150.0, 560.0))
        t_send = 16 + int(len(sl.MSG_HANANE) / 1.5) + 5
        f_send = D.f - 46 + t_send
        snd('tech/notifications/kalimba_deux_notes_01', 0.65, f=f_send)
        for i in range(5):
            snd('tech/notifications/clic_instrument_0%d' % (1 + i % 2), 0.4, f=f_send + 12 + 6 * i)
        snd('ambiance/foule_reactions/acclamations_foule_01', 0.45, f=f_send + 8, dur=2.2, fo=0.8)
        yield 50

        # ============ A13. Hanane, yeux fermés (un petit sourire de papier)
        HN.face = 1; HN.pose('yeux_fermes')
        coupe(kit.gros_plan, HN, duree=30, label='A13 Hanane, le premier message')
        yield 28

        # ============ C1. le canapé, devant la télé : le best-of restauré
        vue_tele()
        plan_tele(z=4.4, cx=-2.0, duree=44, pousse=1.05, label='C1 canapé de dos : le best-of restauré')
        tv(cartes['intro'])
        jingle(0.0, 6.2, vol=0.5, fi=0.02, fo=0.4)
        mus(D.f - 1, 0.0); mus(D.f + 4, -14.0)
        rires(30)
        yield 40
        # C2. la télé : Erzo, 00:00…
        f_erzo = D.f
        tv(cartes['erzo'])
        tele_plein(38, 'C2 insert télé : Erzo, le minuteur')
        snd('tech/notifications/pop_instrument_01', 0.35)
        yield 38
        # C3. contrechamp : Erzo, fier, face à la télé
        st['tv'] = True
        vue_canape_general()
        coupe(kit.gros_plan, K, taille=1.0, duree=36, label='C3 Erzo fier devant la télé')
        yield 36
        # C4. la télé : 00:03… 00:04… neige… Evan
        vue_tele()
        tv('neige', f_erzo + 120); tv(cartes['evan'], f_erzo + 124)
        tele_plein(max(1, f_erzo + 136 - D.f), 'C4 insert télé : 00:04, au suivant')
        snd('tech/glitch/interference_hf_01', 0.3, f=f_erzo + 120, dur=0.25)
        yield max(1, f_erzo + 136 - D.f)
        mus(D.f - 2, -14.0); mus(D.f + 6, 0.0)

        # ============ C5. Erzo debout : QUATRE SECONDES ?!
        vue_canape_general()
        K.face = -1
        alt(K, KA, True, 'crie_et_pointe')
        coupe(kit.gros_plan, KA, duree=dd('QUATRE SECONDES ?!'), pousse=1.0, label='C5 Erzo : QUATRE SECONDES')
        D.cam.shake(12, 6)
        yield kit.replique(D, 'erzo', 'QUATRE SECONDES ?!', acteur=KA, pos='cri', geste='crie_en_pointant', fps=10, apres='crie_et_pointe')
        # C6. plus serré : J'AI SAUVÉ LE SERVEUR !!!
        coupe(kit.gros_plan, KA, taille=1.65, tete=0.05, duree=dd("J'AI SAUVÉ LE SERVEUR !!!"), pousse=1.0, label='C6 Erzo : J AI SAUVÉ LE SERVEUR')
        D.cam.shake(16, 8)
        yield kit.replique(D, 'erzo', "J'AI SAUVÉ LE SERVEUR !!!", acteur=KA, pos='cri')
        # C7. Hanane : Tout ça pour ça.
        HN.face = -1
        coupe(kit.gros_plan, HN, duree=dd('Tout ça pour ça.'), label='C7 Hanane : tout ça pour ça')
        yield kit.replique(D, 'hanane', 'Tout ça pour ça.', pose='regard_en_coin')
        # C8. Luna : très bien
        coupe(kit.gros_plan, L, duree=dd('Moi je trouve que la vidéo était très bien.'), label='C8 Luna : la vidéo était très bien')
        yield kit.replique(D, 'luna', 'Moi je trouve que la vidéo était très bien.', pose='bras_croises_face_yeux_fermes')
        alt(K, KA, False)
        # C9. réaction muette : Erzo, blasé, se rassoit (la vanne retombe)
        K.pose('blase_yeux_mi_clos')
        coupe(kit.gros_plan, K, duree=42, pousse=1.02, label='C9 Erzo blasé (muet)')
        snd('ambiance/rires/gloussements_groupe_01', 0.35, f=D.f + 8, dur=1.0, fo=0.4)
        rires(30, 8)
        yield 40

        # ============ D0. de dos : Ink, lui, est assis face à tout le monde
        vue_tele()
        tv('bestof')
        plan_tele(z=5.4, cx=34.0, cy=42.0, duree=26, pousse=1.04, label='D0 Ink assis à l envers, face à tout le monde')
        yield 24
        # D1. Evan se tourne vers lui
        E.pose('neutre_profil'); E.face = 1
        coupe(kit._coupe, 'deux', 'D1 Evan : de face ?', 60.0, 46.0, 17.0, 30.0, dd('…Tu regardes la télé, toi ? De face ?'), True, 1.03)
        yield kit.replique(D, 'evan', '…Tu regardes la télé, toi ? De face ?', pose='neutre_profil')
        # D2. Ink, de face, la télé derrière lui
        coupe(kit._coupe, 'gros', 'D2 Ink : les logs sont calmes', 72.0, 50.0, 26.0, 30.0, dd('Les logs sont calmes.'), True, 1.03)
        yield kit.replique(D, 'ink', 'Les logs sont calmes.', pose='face_camera')
        # D2b. réaction muette : Evan hausse les épaules (bon… d'accord)
        vue_canape_general()
        E.pose('haussement_d_epaules')
        coupe(kit.gros_plan, E, duree=38, pousse=1.02, label='D2b Evan hausse les épaules (muet)')
        yield 36

        # ============ D3. Sasaki : le lien nitro (insert du téléphone de la sc. 3)
        vue_canape_general()
        coupe(kit.gros_plan, SK, duree=40, label='D3 Sasaki : un lien nitro')
        n = kit.replique(D, 'sasaki', "Les gars… j'ai reçu un lien nitro gratuit.", pose='de_face_parle')
        yield 38
        insert('D3b insert : le lien nitro (comme à la sc. 3)', n - 38)
        D.ui('s03_tel', n - 38, mode='nitro', voile=0.72, zoom=0.98, pousse=0.0015)
        snd('tech/notifications/notif_gazouillis_01', 0.6)
        yield n - 38

        # ============ D4. TOUS : SASAKI NON !!!
        for a, p in ((E, 'surpris_bras_leves_de_face'), (K, 'colere_garde_face'), (L, 'cri_choc_comique_mains_levees'),
                     (DK, 'bras_au_ciel'), (HN, 'crie_bras_tendu'), (AS, 'colere_explose'), (I, 'crie'), (SK, 'sursaut')):
            a.pose(p)
        HN.face = -1; I.face = 1; AS.face = 1; DK.face = -1
        coupe(kit.plan_groupe, AS, I, E, K, SK, DK, HN, L, marge=0.06, pieds=1.02, duree=dd('SASAKI NON !!!'), pousse=1.0, label='D4 TOUS : SASAKI NON')
        for a in (AS, I, E, K, DK, HN, L):
            D.go(D.move(a, dy=9.0, dur=4, e='out'))
        D.go(D.move(SK, dy=14.0, dur=5, e='out'))
        D.cam.shake(22, 8)
        sauts(20)
        n = kit.replique(D, 'darky', 'SASAKI NON !!!', pos='haut', name='Tous', fill='#ffffff', stroke_fill='#1a1a1a', voix=1)
        for p_, v_ in (('evan', 'voix/evan_1'), ('luna', 'voix/luna_2'), ('erzo', 'voix/erzo_1'), ('ashura', 'voix/ashura_1')):
            ev = D.sfx(v_, 0.45, start=kit.voice_onset(v_) if hasattr(kit, 'voice_onset') else 0.0)
            ev['voix'] = p_; ev['cri'] = True
        snd('ambiance/foule_reactions/foule_cris_01', 0.35, dur=1.2, fo=0.5)
        yield 6
        for a in (AS, I, E, K, DK, HN, L):
            D.go(D.move(a, dy=-9.0, dur=6, e='in'))
        D.go(D.move(SK, dy=-14.0, dur=8, e='in'))
        yield n - 6

        # ============ D5. Sasaki : …Je l'ai signalé.
        for k in XT: A[k].y = 13.0
        AS.y = 0.0
        if st['ink_face']: I.y = Y_INK
        SK.face = -1
        coupe(kit.gros_plan, SK, duree=dd("…Je l'ai signalé."), label='D5 Sasaki : je l ai signalé')
        yield kit.replique(D, 'sasaki', "…Je l'ai signalé.", pose='pouce_leve')
        # D6. Darky : BORDEL SAS…
        DK.face = -1
        coupe(kit.gros_plan, DK, duree=dd('BORDEL SAS…'), pousse=1.0, label='D6 Darky : BORDEL SAS')
        D.cam.shake(12, 6)
        yield kit.replique(D, 'darky', 'BORDEL SAS…', pos='cri', geste='crie_poings_leves', fps=8, apres='poings_leves_dents_serrees')
        # D7. plan à deux : …Bien joué, gamin.
        DK.pose('main_tendue'); SK.pose('de_face_joie')
        coupe(kit._coupe, 'deux', 'D7 Darky : bien joué, gamin', 12.0, 38.0, 16.0, 30.0, dd('…Bien joué, gamin.'), True, 1.03)
        yield kit.replique(D, 'darky', '…Bien joué, gamin.', pose='main_tendue')

        # ============ E1. dernier plan : la bande au complet, de dos, devant la télé
        st['ink_face'] = False; st['tv'] = False
        vue_tele()
        st['f_e1'] = D.f
        tv('bestof')
        plan_tele(z=4.7, cx=-2.0, cy=44.0, duree=dd('Enfin. Tranquille.', 6), pousse=0.95, label='E1 la bande au complet, de dos')
        jingle(6.2, 9.0, vol=0.22, fi=0.3, fo=0.5)
        yield 6
        yield kit.replique(D, 'darky', 'Enfin. Tranquille.')
        # E2. la télé : Erzo… 00:00
        f_erzo2 = D.f
        tv(cartes['erzo'])
        tele_plein(44, 'E2 insert télé : Erzo, encore')
        snd('tech/notifications/pop_instrument_01', 0.3)
        yield 44
        # E3. Erzo, de dos, se penche vers la télé
        coupe(kit._coupe, 'large', 'E3 Erzo de dos, la télé au fond', 12.0, 40.0, 8.0, 30.0, 40, True, 1.04)
        K.play('de_dos_debout', fps=4, loop='once')
        yield 38
        # E4. la télé : 00:04, au suivant
        tv('neige', f_erzo2 + 120); tv(cartes['evan'], f_erzo2 + 124)
        tele_plein(max(1, f_erzo2 + 136 - D.f), 'E4 insert télé : toujours quatre secondes')
        snd('tech/glitch/interference_hf_02', 0.3, f=f_erzo2 + 120, dur=0.25)
        yield max(1, f_erzo2 + 136 - D.f)
        # E5. Erzo bondit sur le canapé, le bras tendu vers la télé
        K.face = -1; K.pose('designe_au_loin_de_dos')
        plan_tele(z=5.0, cx=6.0, cy=44.0, duree=dd('TOUJOURS QUATRE ?!', 14), pousse=1.02, label='E5 Erzo : TOUJOURS QUATRE')
        D.go(D.move(K, y=22.0, dur=4, e='out'))
        D.cam.shake(14, 6)
        snd('combat/pas/atterrissage_bois_01', 0.6, at=K, f=D.f + 4)
        n = kit.replique(D, 'erzo', 'TOUJOURS QUATRE ?!', pos='cri')
        rires(60, 8)
        snd('ambiance/rires/gloussements_groupe_01', 0.6, f=D.f + 10, dur=2.2, fo=0.8)
        yield n + 14
        print(f'  [s22] fin du dernier plan à l image {D.f}')
        st['fin'] = D.f
        yield D.N - D.f

    D.run(main())
    # durée réelle de la scène : on coupe au dernier plan
    fin = st.get('fin', D.N)
    D.frames = D.frames[:fin]; D.N = fin
    D.audio = [e for e in D.audio if e.get('f', 0) < fin]
    musique(D, st)
    return D


def musique(D, st):
    """« Careless Summer » puis, sur le dernier plan (E1), la reprise de « Chillin' With My Friends » : fondu enchaîné d'une
    seconde. Fichier composé dans work/s22 (nom = image du raccord : jamais un vieux fichier en cache)."""
    import numpy as np, soundfile as sf
    sr = 48000
    f_e1 = st['f_e1'] or D.N
    out = os.path.join(WORK, f'musique_s22_e{f_e1}.wav')
    if not os.path.exists(out):
        def lis(rel, start, dur):
            tmp = os.path.join(WORK, os.path.splitext(os.path.basename(rel))[0] + '_48k.wav')
            if not os.path.exists(tmp):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(ROOT, rel), '-ar', str(sr), '-ac', '2', tmp], check=True)
            y, _ = sf.read(tmp, dtype='float32', always_2d=True)
            a = int(start * sr)
            return y[a:a + int(dur * sr)]
        t_x = f_e1 / FPS                               # raccord sur la coupe E1
        xf = 1.0
        a = lis(MUS_A, 0.45, t_x + xf / 2)
        b = lis(MUS_B, 1.0, D.N / FPS - t_x + xf / 2 + 2.0)
        n_a = int((t_x - xf / 2) * sr); nx = int(xf * sr)
        g = np.linspace(0, 1, nx, dtype=np.float32)[:, None]
        seg_x = a[n_a:n_a + nx] * np.cos(g * np.pi / 2) + b[:nx] * 1.25 * np.sin(g * np.pi / 2)
        y = np.concatenate([a[:n_a], seg_x, b[nx:] * 1.25])
        sf.write(out, y, sr, subtype='FLOAT')
    kit.musique(D, out, debut_s=0.0, db=0.0, fondu_in=0.3, fondu_out=1.6, cles=sorted(st['cles']),
                credit="« Careless Summer » puis « Chillin' With My Friends » — Eric Matyas, www.soundimage.org (voir plus bas)")


def mesures(D):
    """contacts/s, coupes/min, durée moyenne des plans, trous entre répliques"""
    tl = D.kit['tl']
    dur = D.N / FPS
    cs = sorted({c['image'] for c in tl['coupes']})
    rep = sorted(tl['repliques'], key=lambda r: r['image'])
    trous = [(b['image'] - (a['fin_image'])) / FPS for a, b in zip(rep, rep[1:])]
    for a, b in zip(rep, rep[1:]):
        if b['image'] - a['fin_image'] > 9: print(f"    trou {(b['image'] - a['fin_image']) / FPS:.2f} s : {a['texte'][:30]!r} ({a['fin_image']}) -> {b['texte'][:30]!r} ({b['image']})")
    longs = [(round((b - a) / FPS, 2), a) for a, b in zip(cs, cs[1:] + [D.N]) if b - a > 75]
    m = dict(duree_s=round(dur, 2), coupes=len(cs), coupes_par_min=round(len(cs) / dur * 60, 1),
             plan_moyen_s=round(dur / max(1, len(cs)), 2), plans_longs=longs, contacts=len(tl['impacts']),
             contacts_par_s=round(len(tl['impacts']) / dur, 3), repliques=len(rep),
             trou_max_s=round(max(trous), 2) if trous else 0, trous_sup_0_3=[round(t, 2) for t in trous if t > 0.3],
             fin_derniere_replique=round(rep[-1]['fin_image'] / FPS, 2) if rep else 0)
    print('  MESURES', json.dumps(m, ensure_ascii=False))
    D.kit['tl']['mesures'] = m
    return m


def _build_et_mesure():
    D = build()
    mesures(D)
    return D


def credits_musique():
    p = os.path.join(ROOT, 'out', 'film', NOM + '_credits.txt')
    if not os.path.exists(p): return
    txt = open(p, encoding='utf-8').read()
    if 'Deliciously Sour' in txt: return
    add = ['', 'MUSIQUES (détail)',
           "  « Careless Summer » — Eric Matyas (www.soundimage.org)",
           f'    Fichier : {MUS_A} ; extrait 0,45 s -> raccord sur le dernier plan.',
           "  « Chillin' With My Friends » — Eric Matyas (www.soundimage.org) : reprise sur le dernier plan (musique de la sc. 3)",
           f'    Fichier : {MUS_B} ; à partir de 1,0 s, fondu enchaîné d\'une seconde.',
           '    Licence : Soundimage International Public License (gratuit, attribution obligatoire DANS la vidéo : carton de fin).',
           '    Crédit : « Careless Summer » et « Chillin\' With My Friends » by Eric Matyas www.soundimage.org',
           '  Les deux extraits sont composés dans work/s22/musique_s22_e<image>.wav (fondu enchaîné, rien de synthétisé).',
           '', 'MUSIQUE À LA TÉLÉ (jingle du best-of, comme à la sc. 3)',
           '  « Deliciously Sour » — Matthew Pablo (www.matthewpablo.com), OpenGameArt.org',
           '    Licence : CC-BY 3.0 — https://creativecommons.org/licenses/by/3.0/',
           '    Page : https://opengameart.org/content/deliciously-sour',
           f'    Fichier : {JINGLE_SRC} (converti en WAV 48 kHz : {JINGLE}) ; extraits, fondus, niveau bas.']
    open(p, 'a', encoding='utf-8').write('\n'.join(add) + '\n')


if __name__ == '__main__':
    kit.run(_build_et_mesure, NOM, fondu=(6, 14), titre='scène 22 — Le lendemain')
    credits_musique()
