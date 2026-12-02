"""SCÈNE 5 « Bienvenue » (5:25 -> 6:40 dans la structure, fiche story/structure.md §4 sc. 5) — l'arrivée de Metallix.

  python3 -I scenes/s05_bienvenue.py            construit, mixe, rend out/film/s05.mp4 (+ timeline, crédits, planche)
  python3 -I scenes/s05_bienvenue.py build      construction + timeline + crédits + mesures de rythme (rapide)
  python3 -I scenes/s05_bienvenue.py png [f …]  images de contrôle (out/film/s05_controle/) + planche-contact

Déroulé (recette MunkyBoi, analysis/ref_munkyboi.md §2 : tension, puis tout explose en moins de 2 s) :
  #général dans le noir, seule la télé rougeoie -> l'écran se bombe -> un rayon glitché frappe le sol (coup « final » :
  2 images blanches, secousse ±160 px qui décroît, dézoom, cratère) -> la bande est PROJETÉE des deux côtés (glissades,
  traînées de poussière) -> fumée, silhouette (« …Ink ? C'est toi ? » / « Je suis à côté de toi, abruti. ») -> les yeux
  rouges s'allument en 16 images -> propulseurs -> blanc 1 + N&B 1 -> la fumée, les feuilles et les vitres soufflées ->
  crash zoom ×2,27 en 10 images -> scanner en inserts courts, chaque fiche claque en rouge sur le visage du scanné ->
  Darky charge (« GRILLE-PAIN DE WISH ! ») : revers de main sans même le regarder, Darky projeté (coup lourd) -> la fiche
  de Sasaki (« ACCÈS FOURNI PAR CE MEMBRE. MERCI. ») -> « J'ai lu tous vos messages » -> Metallix fond sur Erzo en
  5 images (« Surtout ceux-là. ») -> « Joyeux anniversaire. » : tir de canon dans le tableau BON ANNIV' (coup lourd sur le
  décor) -> « C'est le dernier. » -> Ashura se téléporte devant lui : « Tant que le staff est là, tu touches à rien. »

Géographie (#général, vue 'general' : le mur du fond, les fenêtres, le tableau ; la télé est derrière la caméra) :
  avant : la bande debout devant le canapé, face à la télé ; le rayon frappe le sol au centre (x 0, d 20).
  après le souffle : Metallix au centre ; à gauche (regardent à droite) Erzo, Ink, Evan ; à droite (regardent à gauche)
  Darky, Sasaki, Ashura, Luna, Hanane. Vue 'tele' (contrechamp) seulement pour la télé et le rayon.
"""
import os, sys, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop  # noqa: F401  (en premier : les décors intérieurs s'enregistrent après celui de la cour)
from engine import kit, decor_interieurs as di, decor_ecole as de, ui, paths
from engine import s05_bienvenue  # noqa: F401  (effets s05_rayon, s05_fiche, s05_vitres, s05_nb, s05_lueur)
from engine.director import FPS, ease
from engine.camera import Cam
from engine.gfx import W, H
from engine.moves import smoke_to

kit.TEMPO_DIALOGUE = 1.3 ; kit.PAUSE_DIALOGUE = 15     # consigne : rapide pour les combats, PAS pour les dialogues

NOM = 's05'
N = 2235
MUSIQUE = 'assets/music/libres/04_arrivee_mechant/theyre_here.mp3'
MUS_T = 47.8

HEROS = ('evan', 'ink', 'erzo', 'darky', 'sasaki', 'ashura', 'luna', 'hanane')
X_AVANT = {'evan': -165.0, 'ink': -112.0, 'erzo': -60.0, 'darky': 52.0, 'sasaki': 104.0, 'ashura': 156.0, 'luna': 206.0,
           'hanane': 254.0}
X_APRES = {'erzo': -150.0, 'ink': -206.0, 'evan': -264.0, 'darky': 150.0, 'sasaki': 214.0, 'ashura': 274.0, 'luna': 332.0,
           'hanane': 392.0}
POSE_AVANT = {'evan': 'neutre_de_face', 'ink': 'face_camera', 'erzo': 'de_face_determine', 'darky': 'neutre_face_camera',
              'sasaki': 'de_face_neutre', 'ashura': 'face_camera', 'luna': 'bras_croises_face_neutre',
              'hanane': 'de_face_poings_sur_hanches'}
POSE_SOUFFLE = {'evan': 'sursaut', 'ink': 'main_tendue_stop', 'erzo': 'garde_profil_b', 'darky': 'touche',
                'sasaki': 'se_protege_peur', 'ashura': 'bras_croises_garde', 'luna': 'mains_devant_visage',
                'hanane': 'main_levee_pres_du_visage'}
POSE_APRES = {'evan': 'neutre_profil', 'ink': 'garde_poings_leves', 'erzo': 'neutre_garde_profil',
              'darky': 'poings_leves_dents_serrees', 'sasaki': 'recule_effraye', 'ashura': 'garde_prete', 'luna': 'en_garde',
              'hanane': 'regard_en_coin'}
GAUCHE = ('erzo', 'ink', 'evan')
TELE_C = ((di.TELE_ECRAN['x0'] + di.TELE_ECRAN['x1']) / 2, (di.TELE_ECRAN['y0'] + di.TELE_ECRAN['y1']) / 2, di.TELE_ECRAN['d'])
SOL_IMPACT = (-4.0, 0.0, 18.0)
TABLEAU = (0.0, 112.0, 150.0)
FUMEE = ('#1e141c', '#5a3c46', '#a4808a')
RIM_LUNE = dict(color='#a9c6ff', amt=0.55, light=(-1.0, 0.75), width=1, halo=0.16, keep_outline=True)
RIM_METALLIX = dict(color='#cfe6ff', amt=0.9, light=(-1.0, 0.8), width=1, halo=0.45)
RIM_SCAN = dict(color='#ffe8e0', amt=0.95, light=None, width=1, halo=0.7)


def build():
    D, S = kit.scene(images=N, vue=di.bg('tele', 'noir'), lumiere='noir')
    cam = D.cam
    TL = D.kit['tl']
    TL.setdefault('blancs', [])
    CAT = kit.catalogue_sons()
    CUR = dict(vue='tele')

    A = {k: kit.acteur(D, k, X_AVANT[k], face=1, pose=POSE_AVANT[k]) for k in HEROS}
    E, I, K, DK, SA, AS, LU, HA = (A[k] for k in HEROS)
    M = kit.acteur(D, 'metallix', 0.0, face=1, pose='face'); M.visible = False
    KA = kit.acteur(D, 'erzo_alt', X_APRES['erzo'], face=1, pose='crie_et_pointe'); KA.visible = False
    for a in A.values(): S.rim(a, **RIM_LUNE)
    S.rim(KA, **RIM_LUNE)
    S.rim(M, **RIM_METALLIX)
    kit.musique(D, MUSIQUE, debut_s=MUS_T, db=0, fondu_in=0.05, fondu_out=1.0)

    # ------------------------------------------------------------------ outils
    def sfx(nom, vol=1.0, f=None, at=None, coup=None, **kw):
        return kit.sfx(D, nom, vol, at=at, f=f, coup=coup, **kw)

    def montre(*acts):
        keep = set(acts)
        for a in list(A.values()) + [M, KA]: a.visible = a in keep

    def tous():
        montre(*A.values(), M)

    def lueur_tele(n=900):
        if CUR['vue'] == 'general': di.ecran(D, n, 'rouge', vue='general', lueur=0.75)
        else: di.ecran(D, n, 'rouge', vue='tele', lueur=1.0)

    def vue(nom):
        if nom != CUR['vue']:
            kit.decor(D, di.bg(nom, 'noir'))
            CUR['vue'] = nom

    def coupe(label, cx, cy, z, hc=30.0, nom_vue='general', plan='action', roll=0.0, pousse=None, duree=90):
        """COUPE franche (décor, caméra, timeline) ; lente poussée si `pousse`"""
        kit._annule_triche(D)
        vue(nom_vue)
        for e in D.fxs:
            if e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in D.actors: a.trail_n = 0
        cam.free(); cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=False)
        if pousse: cam.to(duree, 'lin', zmul=pousse)
        D.kit['plan'] = plan; D.kit['cadre'] = None
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=plan, label=label, z=round(z, 2)))
        lueur_tele()

    def kp(fn, *args, nom_vue='general', **kw):
        """cadrage du kit dans une vue donnée (+ lueur de la télé)"""
        vue(nom_vue)
        r = fn(D, *args, **kw)
        lueur_tele()
        return r

    def cadre(a, z, sx=0.5, pieds=0.86):
        return a.x - (sx - 0.5) * W / z, a.y + (pieds - 0.5) * H / z

    def U():
        return H / (cam.z * cam.zmul)

    def white(n=1, delay=0):
        f0 = D.f + delay
        if TL['blancs'] and f0 - TL['blancs'][-1]['image'] < 90:
            kit.avertir(D, f'blanc refusé à {f0} (trop près du précédent)'); return None
        TL['blancs'].append(dict(image=f0, images=n))
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'W': dict(sil=(247, 253, 253)), 'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 48)),
            'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26))}

    def teinte(V, seq='qWrq'):
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        kit.maintenant(D, g(), 'fx')

    def secousse(amp, n, k=0.7):
        """tremblement qui décroît de ×k par image (le moteur alterne les signes)"""
        def g():
            a_ = float(amp)
            for i in range(n):
                cam.shake(a_, 2); a_ *= k
                yield 1
        kit.maintenant(D, g(), 'fx')

    def emettre(n, every, fn):
        def g():
            for i in range(n):
                if i % every == 0: fn(i)
                yield 1
        D.go(g(), 'fx')

    def glisse(a, x1, n=12, e='out3', poussiere=True):
        D.go(D.move(a, x=x1, dur=n, e=e))
        if poussiere:
            emettre(n, 2, lambda i: D.fx('puff', 14, 'over', x=a.x, y=0, kind='skid' if i < n * 0.6 else 'dust_s',
                                          scale=0.9, flip=x1 < a.x, vx=0.4 * (1 if x1 > a.x else -1)))

    def fiche(a, threat, lignes=(), n=60, cote=None, scale=0.92, y=0.15, delay=0):
        """la fiche rouge claque sur le visage du scanné (gros plan : de l'autre côté du visage)"""
        if cote is None: cote = 'droite' if a.face > 0 else 'gauche'
        w_, _ = ui.card_size(dict(who=a.char.replace('_alt', ''), threat=threat, scale=scale))
        x = W * 0.53 if cote == 'droite' else W * 0.47 - w_
        sfx('puissance/electricite/disjoncteur_02', 0.55, f=D.f + delay)
        sfx('tech/glitch/interference_hf_02', 0.35, f=D.f + delay, dur=0.5, fo=0.15)
        return D.fx('s05_fiche', n, 'top', delay=delay, who=a.char.replace('_alt', ''), threat=threat, lignes=list(lignes),
                    x=x, y=H * y, scale=scale, slam=3)

    def scanner(a, n, threat, msg=None, lock_at=8, z=None, sx=0.5, glitch_at=(), start=(-330.0, 170.0)):
        """insert VUE SCANNER (vue 'general' teintée en rouge) sur `a`, cible nette et claire, fiche + message"""
        zz = z or 0.46 * H / kit.hauteur_debout(a)
        cx, cy = cadre(a, zz, sx=sx, pieds=0.80)
        coupe(f'scanner {a.char}', cx, cy, zz, plan='scanner', pousse=1.03, duree=n)
        old = (a.rim, a.noblur, a.white)
        S.rim(a, **RIM_SCAN); a.noblur = True; a.white = 0.22
        S.scan(n, target=a, lock_at=lock_at, card=dict(threat=threat, t0=lock_at + 8), msg=msg, glitch_at=glitch_at,
               start=start, roles=ROLES, roles_label='CIBLES 8', max_s=2.2, tint=0.0)
        # la teinte rouge du scanner est LIMITÉE AU CADRE de la cible : le reste de l'image garde ses couleurs
        D.fx('s05_zone', n, 'screen', box=kit.bbox(a), marge=0.32, feather=48, dim=0.82)
        sfx('tech/glitch/interference_hf_04', 0.32, dur=n / FPS, fi=0.03, fo=0.12, start=0.2)
        sfx('tech/servos/servo_petit_20deg', 0.35, f=D.f + lock_at, dur=0.2, fo=0.05)
        sfx('puissance/electricite/disjoncteur_01', 0.42, f=D.f + lock_at)
        sfx('tech/clavier/clavier_rapide_04', 0.20, f=D.f + lock_at + 11, start=0.3, dur=0.36, fi=0.01, fo=0.06)

        def fin():
            yield n
            a.rim, a.noblur, a.white = old
        D.go(fin(), 'fx')

    ROLES = [('evan', ''), ('ink', ''), ('ashura', ''), ('luna', ''), ('erzo', ''), ('hanane', ''), ('sasaki', ''), ('darky', '')]

    def contact_x(Att, att_spec, Vic, vic_spec, side, lo=3, far=160.0):
        """x de Vic (côté `side` de Att) où l'image att_spec de Att touche l'image vic_spec de Vic AU PIXEL (premier
        recouvrement >= lo px en s'approchant de loin, par pas de 0,25)"""
        sv_a = (Att.gk, Att.faces, Att.air); sv_v = (Vic.gk, Vic.faces, Vic.air, Vic.x)
        Att.pose(*att_spec) if isinstance(att_spec, tuple) else Att.pose(att_spec)
        Vic.pose(*vic_spec) if isinstance(vic_spec, tuple) else Vic.pose(vic_spec)
        best = None
        for k in range(int(far * 4)):
            Vic.x = Att.x + side * (far - k * 0.25)
            if S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic) >= lo:
                best = Vic.x; break
        Att.raw(*sv_a); Vic.raw(*sv_v[:3]); Vic.x = sv_v[3]
        return best if best is not None else Att.x + side * 30.0

    # ================================================================== DÉROULÉ
    def main():
        # ---------------------------------------------------------- 1. vue 'tele' : la bande de dos, la télé rouge
        montre(E, K)
        E.x, E.d, E.face = -64.0, -95.0, 1; E.pose('de_dos')
        K.x, K.d, K.face = 58.0, -95.0, 1; K.pose('de_dos')
        coupe('1 télé rouge, la bande de dos', -4, 46, 4.2, hc=40, nom_vue='tele', plan='large', pousse=1.06, duree=40)
        mem = S.members(8, dur=70)
        sfx('puissance/electricite/bourdonnement_ht_02', 0.55, dur=4.6, fi=0.3, fo=0.4)
        sfx('puissance/grondements/grondement_fond_01', 0.6, dur=5.0, fi=1.0, fo=0.5)
        sfx('tech/glitch/interference_hf_01', 0.28, f=D.f + 12, dur=0.6, fi=0.05, fo=0.2)
        yield 18
        D.glitch(2, 0.5)
        yield 20

        # ---------------------------------------------------------- 2. la bande face à la télé, éclairée en rouge
        for k, a in A.items(): a.x, a.d, a.face = X_AVANT[k], 0.0, 1; a.pose(POSE_AVANT[k])
        montre(*A.values())
        kp(kit.plan_groupe, E, I, K, DK, SA, AS, LU, HA, marge=0.05, duree=46, label='2 la bande dans le noir', pousse=1.03)
        sfx('voix/sasaki/sasaki_euh_01', 0.55, f=D.f + 20, at=SA)
        yield 22
        SA.pose('hesite_main_a_la_bouche')
        yield 22

        # ---------------------------------------------------------- 3. l'écran se bombe
        montre()
        coupe('3 l\'écran se bombe', TELE_C[0], 55, 9.5, hc=55, nom_vue='tele', plan='insert', pousse=1.18, duree=44)
        di.ecran(D, 60, 'rouge', vue='tele', bombe=(4, 34, 0.42), lueur=1.3)
        sfx('puissance/charge/montee_puissance_03', 0.75, dur=1.6, fo=0.1)
        sfx('tech/glitch/champ_electromagnetique_02', 0.55, dur=1.5, fi=0.2, fo=0.1)
        yield 14; D.glitch(2, 0.6)
        yield 12; D.glitch(2, 0.8)
        yield 8; D.glitch(2, 1.0)
        yield 8

        # ---------------------------------------------------------- 4. GP Sasaki (la main devant la bouche)
        SA.pose('choque')
        montre(*A.values())
        kp(kit.gros_plan, SA, taille=0.9, duree=16, label='4 GP Sasaki', pousse=1.04)
        sfx('puissance/electricite/court_circuit_03', 0.45)
        yield 16

        # ---------------------------------------------------------- 5. LE RAYON (coup « final » sur le sol)
        montre(E, K)
        E.x, E.d = -64.0, -95.0; E.pose('de_dos'); K.x, K.d = 58.0, -95.0; K.pose('de_dos')
        coupe('5 le rayon frappe le sol', -4, 40, 3.3, hc=40, nom_vue='tele', plan='action')
        di.ecran(D, 60, 'rouge', vue='tele', bombe=(0, 1, 0.42), lueur=1.8)
        F_RAY = D.f + 4
        sfx('tech/lasers/decharge_electrique_hp_02', 0.9, f=F_RAY)
        sfx('puissance/explosions/explosion_enorme_02', 1.0, f=F_RAY + 1, coup=4)
        sfx('puissance/foudre/tonnerre_court_01', 0.8, f=F_RAY + 1)
        sfx('tech/glitch/interference_hf_06', 0.6, f=F_RAY, dur=1.0, fo=0.3)
        sfx('combat/sol/sol_craque_02', 0.8, f=F_RAY + 2)
        sfx('puissance/debris/retombee_debris_02', 0.7, f=F_RAY + 10)
        yield 4
        white(2)
        kit.impact(D, 'metallix', 'sol', 4, 'rayon glitché de la télé dans le sol (coup final sur le décor)')
        D.fx('s05_rayon', 16, 'over', a=TELE_C, b=SOL_IMPACT, vue='tele', w=46, grow=2, fade=6)
        D.decal('crater', SOL_IMPACT[0], SOL_IMPACT[2], 34)
        D.decal('scorch', SOL_IMPACT[0], SOL_IMPACT[2], 48)
        yield 2
        secousse(160, 14, 0.8)
        cam.to(14, 'out', zmul=0.66)                                   # dézoom 3 %/image
        D.zoomblur(W / 2, H * 0.62, 0.35, 3)
        D.fx('lines_r', 6, 'screen', sx=W / 2, sy=H * 0.66, n=64, inner=0.22, alpha=0.75, color=(255, 255, 255), fadeout=4)
        for i, (k_, ox) in enumerate((('fire_xl', 0), ('smoke_xl', -22), ('smoke_xl', 24), ('fire_l', 10))):
            D.fx('puff', 26, 'over', x=SOL_IMPACT[0] + ox, y=6, d=SOL_IMPACT[2], kind=k_, scale=1.3, vx=ox * 0.04, vy=0.6, delay=i)
        D.fx('sparks', 22, 'over', x=SOL_IMPACT[0], y=8, d=SOL_IMPACT[2], n=40, speed=0.05 * U(), scheme='red', ang=90, spread=170, g=0.003 * U())
        D.fx('debris', 30, 'over', x=SOL_IMPACT[0], y=6, d=SOL_IMPACT[2], n=26, speed=0.06 * U(), ang=90, spread=150, pal='dark', size=1.0, g=0.004 * U())
        D.fx('ring', 14, 'under', x=SOL_IMPACT[0], y=0.5, d=SOL_IMPACT[2], r0=4, r1=170, flat=0.22, width=3.5, alpha=0.9)
        glisse(E, E.x - 150, 9, poussiere=False); glisse(K, K.x + 150, 9, poussiere=False)   # la bande soufflée hors champ
        yield 22

        # ---------------------------------------------------------- 6. PROJETÉS des deux côtés (vue 'general')
        for k, a in A.items():
            a.x, a.d = X_AVANT[k], 0.0
            a.face = 1 if k in GAUCHE else -1
            a.pose(POSE_SOUFFLE[k])
        tous(); M.visible = False
        z6 = 2.9
        coupe('6 la bande projetée des deux côtés', 50, (0.84 - 0.5) * H / z6, z6, plan='action')
        secousse(40, 10, 0.75)
        for k, a in A.items():
            glisse(a, X_APRES[k], 13 + (3 if k in ('darky', 'hanane') else 0))
        smoke_to(S, 0.42, 14, pal=FUMEE)
        for ox in (-40, 0, 40):
            D.fx('puff', 40, 'under', x=ox, y=4, d=20, kind='smoke_xl', scale=1.6, vx=ox * 0.03, vy=0.15, alpha=0.8)
        de.feuilles(D, 46, 0, 12, 20, n=22, souffle=5.0, vent=0.0, chute=0.35, etendue=(40, 12, 40), lumiere='nuit', vue='cour')
        sfx('puissance/vent/souffle_puissant_02', 0.8)
        sfx('combat/chutes/glissade_pierre_03', 0.6, at=-200)
        sfx('combat/chutes/glissade_pierre_05', 0.6, at=250)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.55)
        yield 16
        sfx('combat/chutes/impact_mur_02', 0.55, at=DK)
        for k, a in A.items(): a.pose(POSE_APRES[k])
        yield 18

        # ---------------------------------------------------------- 7. la silhouette dans la fumée
        M.visible = True; M.x, M.y, M.d, M.face = 0.0, 0.0, 0.0, 1; M.pose('face'); M.sil = (40, 24, 34)
        S.rim(M, None)
        z7 = 0.36 * H / kit.hauteur_debout(M)
        cx, cy = cadre(M, z7, pieds=0.80)
        coupe('7 silhouette dans la fumée', cx, cy, z7, plan='large', pousse=1.05, duree=70)
        smoke_to(S, 0.50, 20, pal=FUMEE)
        for ox, dl in ((-50, 0), (52, 6), (0, 12), (-20, 30), (30, 44)):
            D.fx('puff', 60, 'under', x=ox, y=10, d=30, kind='smoke_xl', scale=1.9, vx=0.05 * (1 if ox > 0 else -1), vy=0.08, alpha=0.9, delay=dl)
        sfx('puissance/debris/retombee_debris_04', 0.45)
        sfx('ambiance/vent/vent_sifflement_interieur_01', 0.35, dur=4.0, fi=0.3, fo=1.0)
        yield 40

        # ---------------------------------------------------------- 8. « …Ink ? C'est toi ? »
        I.face = 1; K.face = 1; I.pose('neutre'); K.pose('main_a_la_joue_dubitatif')
        kp(kit.plan_a_deux, I, K, duree=120, label='8 Erzo et Ink', pousse=1.03)
        yield 3
        yield kit.replique(D, 'erzo', "…Ink ? C'est toi ?", pose='parle_bouche_ouverte', apres='main_a_la_joue_dubitatif')

        # ---------------------------------------------------------- 9. « Je suis à côté de toi, abruti. »
        kp(kit.champ, I, K, duree=120, label='9 champ Ink (amorce Erzo)', pousse=1.03)
        yield 2
        n9 = kit.replique(D, 'ink', 'Je suis à côté de toi, abruti.', pose='blase')
        yield n9 - 8
        K.face = -1; K.pose('gene_se_gratte_la_tete')                # réaction muette : Erzo se gratte la tête
        yield 14

        # ---------------------------------------------------------- 10. les yeux rouges s'allument (16 images)
        I.face = 1; K.face = 1
        kp(kit.gros_plan, M, taille=2.3, tete=0.18, duree=70, label='10 TGP silhouette : les yeux', pousse=1.06)
        M.eyes = None
        yield 6
        S.eyes(M, 1.0, 16)
        sfx('combat/metal/metal_grave_02', 0.9)
        sfx('puissance/grondements/grondement_sol_02', 0.7)
        sfx('tech/notifications/ding_instrument_grave_01', 0.45)
        yield 30
        sfx('ambiance/coeur/battement_coeur_unique_01', 0.8)
        yield 28

        # ---------------------------------------------------------- 11. le rire meurt
        K.pose('serieux_3_4'); I.pose('garde_poings_leves')
        kp(kit.plan_a_deux, I, K, duree=24, label='11 le rire meurt', pousse=1.02)
        yield 24

        # ---------------------------------------------------------- 12. les propulseurs s'allument
        z12 = 14.0
        coupe('12 TGP pieds : propulseurs', M.x, 22, z12, hc=8, plan='insert', pousse=1.05, duree=30)
        S.thrusters(M, 34, power=1.0, ang=-90, fadein=6)
        D.fx('s05_lueur', 34, 'under', x=M.x, y=2, d=0, r=40, color=(40, 120, 255), gain=0.9, fadein=8, pulse=0.3)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.8, dur=1.6, fi=0.2, fo=0.1)
        sfx('puissance/vent/souffle_propulseur_01', 0.6, f=D.f + 10)
        de.feuilles(D, 30, M.x, 2, 10, n=10, souffle=1.2, vent=0.0, chute=-0.1, etendue=(30, 2, 20), lumiere='nuit', vue='cour')
        yield 30

        # ---------------------------------------------------------- 13. LE SOUFFLE : blanc 1 + N&B 1, tout vole
        M.sil = None; S.rim(M, **RIM_METALLIX); M.pose('neutre_variante_sombre')
        z13 = 2.6
        coupe('13 le souffle des propulseurs', 0, (0.84 - 0.5) * H / z13, z13, plan='action')
        TL['souffle'] = D.f
        white(1)
        D.fx('s05_nb', 1, 'top', delay=1)
        smoke_to(S, 0.0, 7, pal=FUMEE)
        S.thrusters(M, 24, power=1.6, ang=-90, fadein=1, fadeout=10)
        D.fx('lines_r', 14, 'screen', delay=2, x=M.x, y=M.y + 50, n=72, inner=0.18, alpha=0.85, color=(250, 250, 255), fadeout=8)
        D.fx('ring', 16, 'under', delay=2, x=M.x, y=0.5, r0=10, r1=420, flat=0.2, width=4.0, alpha=0.85)
        D.fx('sparks', 20, 'over', delay=2, x=M.x, y=10, n=46, speed=0.05 * U(), scheme='fire', ang=90, spread=180, g=0.002 * U())
        for i, ox in enumerate((-60, -20, 20, 60)):
            D.fx('puff', 22, 'over', delay=2, x=M.x + ox, y=6, d=10, kind='smoke_l', scale=1.4, vx=ox * 0.12, vy=0.2)
        de.feuilles(D, 70, 0, 20, 30, n=46, souffle=7.5, vent=0.0, chute=0.3, etendue=(120, 30, 80), lumiere='nuit', vue='cour', delay=2)
        # les vitres des deux fenêtres soufflées
        c13 = Cam(*cam.tup())
        P, R = di._proj_fx(c13, 'general')
        rects = []
        for (x0, x1, y0, y1) in di.GEN_FENETRES:
            ax_, ay_, _ = di._pt(P, R, x0, y1, 150.0); bx_, by_, _ = di._pt(P, R, x1, y0, 150.0)
            rects.append((min(ax_, bx_), min(ay_, by_), max(ax_, bx_), max(ay_, by_)))
        D.fx('s05_vitres', 34, 'over', delay=2, rects=rects, n=60, speed=30, g=1.6, size=1.2)
        D.decal('mur_fissure', -340, 110, 60)
        for k, a in A.items():
            glisse(a, X_APRES[k] + (-26 if k in GAUCHE else 26), 10)
        secousse(30, 12, 0.72)
        sfx('puissance/explosions/explosion_enorme_04', 1.0, coup=4)
        sfx('puissance/vent/souffle_puissant_04', 0.9, f=D.f + 1)
        sfx('puissance/verre/verre_fracas_02', 0.85, f=D.f + 2, at=-340)
        sfx('puissance/verre/eclats_retombent_03', 0.6, f=D.f + 14, at=-340)
        sfx('ambiance/papier/feuilles_qui_volent_02', 0.7, f=D.f + 3)
        kit.impact(D, 'metallix', 'salle', 4, 'souffle des propulseurs : fumée, feuilles et vitres soufflées')
        yield 28
        for k, a in A.items(): a.x = X_APRES[k]

        # ---------------------------------------------------------- 14. CRASH ZOOM : Metallix en entier
        za = 0.40 * H / kit.hauteur_debout(M)
        hM = kit.hauteur_debout(M)
        coupe('14 crash zoom sur Metallix', M.x, M.y + hM * 0.5, za, hc=hM * 0.5, plan='gros')
        cam.to(10, 'io', z=za * 2.27, cy=M.y + hM * 0.78, hc_base=hM * 0.62)
        yield 5
        M.pose('tete_vers_camera')
        S.eyes(M, 1.0, 2, streak=0.6)
        sfx('combat/whoosh/whoosh_lourd_05', 0.6)
        yield 5
        cam.to(9, 'out', zmul=1.09)
        sfx('tech/servos/servo_gros_45deg_a', 0.5, dur=0.6, fo=0.1)
        yield 10
        cam.to(46, 'lin', zmul=1.09 * 1.10)
        yield 40

        # ---------------------------------------------------------- 15. SCANNER : Evan
        for k, a in A.items(): a.pose(POSE_APRES[k])
        tous()
        S.eyes(M, 1.0, 1, streak=0.0)
        scanner(E, 50, 'MENACE : ÉLEVÉE', msg=dict(text='FORCE : 8 MEMBRES', mode='type', t0=26, cps=3.0), lock_at=10)
        yield 50

        # ---------------------------------------------------------- 16. la fiche claque sur Evan
        kp(kit.gros_plan, E, duree=36, label='16 GP Evan + fiche', pousse=1.04)
        E.pose('gene_sueur')
        fiche(E, 'MENACE : ÉLEVÉE', [('FORCE : 8 MEMBRES', '#ff6a50', False)], n=36)
        yield 36

        # ---------------------------------------------------------- 17. SCANNER : Ink puis le staff
        scanner(I, 36, 'MENACE : ÉLEVÉE', lock_at=6, start=(-200.0, 120.0))
        yield 36
        # ---------------------------------------------------------- 17b. plan normal : Metallix se tourne vers le staff
        M.face = 1; M.pose('neutre')
        kp(kit.plan_groupe, M, AS, LU, marge=0.06, duree=40, label='17b Metallix se tourne vers le staff', pousse=1.03)
        S.eyes(M, 1.0, 2, streak=0.6)
        sfx('tech/servos/servo_moyen_45deg', 0.5, at=M)
        yield 12
        AS.pose('rictus_se_reprend')
        yield 14
        AS.pose('garde_prete')
        scanner(AS, 26, 'MENACE : MOYENNE', lock_at=4, start=(-160.0, 90.0))
        yield 26
        scanner(LU, 24, 'MENACE : MOYENNE', lock_at=3, start=(-120.0, 60.0))
        yield 24

        # ---------------------------------------------------------- 18. plan à deux Ashura / Luna, deux fiches
        AS.pose('rictus_se_reprend'); LU.pose('bras_croises_mefiante')
        kp(kit.plan_a_deux, AS, LU, duree=40, label='18 Ashura et Luna + fiches', pousse=1.03)
        fiche(AS, 'MENACE : MOYENNE', n=40, cote='gauche', scale=0.70, y=0.12)
        fiche(LU, 'MENACE : MOYENNE', n=37, cote='droite', scale=0.70, y=0.40, delay=3)
        yield 40

        # ---------------------------------------------------------- 19. SCANNER : Erzo (« DONNÉES INCOMPLÈTES »)
        AS.pose('garde_prete'); LU.pose('en_garde')
        scanner(K, 46, 'MENACE : NÉGLIGEABLE', lock_at=8, glitch_at=(20, 30),
                msg=dict(text='DONNÉES INCOMPLÈTES — IGNORÉ', mode='glitch', t0=24, glitch=0.6))
        yield 46

        # ---------------------------------------------------------- 20. « NÉGLIGEABLE ?? »
        KA.x, KA.d, KA.face = K.x, 0.0, 1
        montre(*[a for a in A.values() if a is not K], M, KA)
        KA.pose('crie_et_pointe')
        kp(kit.gros_plan, KA, duree=44, label='20 GP Erzo crie', pousse=1.05)
        fiche(KA, 'MENACE : NÉGLIGEABLE', [('DONNÉES INCOMPLÈTES — IGNORÉ', '#ffe2dc', True)], n=24, scale=0.8)
        cam.shake(10, 8)
        yield kit.replique(D, 'erzo', 'NÉGLIGEABLE ??', acteur=KA, pos='cri', geste='crie_en_pointant', fps=8, apres='crie_et_pointe')
        tous(); KA.visible = False

        # ---------------------------------------------------------- 20b. plan normal : Darky se fout de lui
        DK.face = -1; DK.pose('neutre_face_camera')
        kp(kit.gros_plan, DK, duree=60, label='20b GP Darky ricane', pousse=1.03)
        yield 3
        DK.play('rire', fps=7, loop='once')
        sfx('voix/generique/rire_homme_01', 0.6, at=DK)
        yield 30
        DK.pose(POSE_APRES['darky'])

        # ---------------------------------------------------------- 21. SCANNER : Hanane / elle le fixe
        scanner(HA, 36, 'MENACE : NÉGLIGEABLE', lock_at=6, glitch_at=(18,),
                msg=dict(text='DONNÉES INCOMPLÈTES — IGNORÉ', mode='glitch', t0=16, glitch=0.6), start=(200.0, 120.0))
        yield 36
        HA.pose('regard_camera')
        kp(kit.gros_plan, HA, duree=36, label='21 GP Hanane le fixe', pousse=1.025)
        fiche(HA, 'MENACE : NÉGLIGEABLE', [('DONNÉES INCOMPLÈTES — IGNORÉ', '#ffe2dc', True)], n=36, scale=0.8)
        yield 36
        HA.pose('regard_en_coin')

        # ---------------------------------------------------------- 22. SCANNER : Darky (« POIDS : EXCESSIF »)
        scanner(DK, 34, 'MENACE : AUCUNE', lock_at=5, msg=dict(text='POIDS : EXCESSIF', mode='type', t0=16, cps=3.0),
                start=(-180.0, 140.0))
        yield 34

        # ---------------------------------------------------------- 23. « POIDS EXCESSIF ?? »
        DK.pose('choque_moustache_roussie')
        kp(kit.gros_plan, DK, duree=46, label='23 GP Darky', pousse=1.04)
        fiche(DK, 'MENACE : AUCUNE', [('POIDS : EXCESSIF', '#ff6a50', False)], n=30, scale=0.8)
        yield kit.replique(D, 'darky', 'POIDS EXCESSIF ??', pose='surprise_main_tendue')

        # ---------------------------------------------------------- 24. Darky charge… revers de main, PROJETÉ (coup lourd)
        DK.face = -1
        DK.play('court', fps=12, loop='loop')
        x_hit = contact_x(M, ('revers_de_main_de_face', 1), DK, ('projete', 0), side=+1)
        M.face = 1; M.pose('face')
        zc = 4.2
        cx, cy = cadre(DK, zc, sx=0.62, pieds=0.84)
        coupe('24 Darky charge', cx, cy, zc, plan='action')
        cam.follow(DK, z=zc, sp=0.35, offx=-40, offy=0)
        n24 = kit.replique(D, 'darky', 'JE VAIS TE DÉMONTER, GRILLE-PAIN DE WISH !', pos='haut', dur=68)   # combat : tempo serré ; en haut : les persos sont en bas du cadre
        D.fx('lines_d', 40, 'screen', ang=180, n=26, speed=260, len=520, alpha=0.32, color=(240, 236, 230), fadein=3, fadeout=6)
        t_run = 36
        D.go(D.move(DK, x=x_hit, dur=t_run, e='in'))
        for k_ in range(0, t_run, 6):
            sfx('ambiance/pas/pas_parquet_02', 0.5, f=D.f + k_, at=DK, dur=0.25, fo=0.05)
        emettre(t_run, 4, lambda i: D.fx('puff', 12, 'over', x=DK.x + 14, y=0, kind='dust_s', scale=0.8, vx=0.5))
        yield t_run - 8
        # le revers (anticipation 6 images, la caméra pousse) — Metallix ne le regarde même pas
        cam.free()
        zr = 6.0
        coupe('24b le revers', (M.x + x_hit) / 2 + 10, cadre(M, zr, pieds=0.84)[1], zr, plan='action')
        cam.to(6, 'in', zmul=1.12)
        M.pose('revers_de_main_de_face', k=0)
        sfx('combat/whoosh/whoosh_lourd_08', 0.8, f=D.f + 5, at=M)
        yield 8
        # CONTACT
        DK.x = x_hit; DK.pose('projete', k=0)
        M.pose('revers_de_main_de_face', k=1)
        kit.impact(D, M, DK, 3, 'revers de main de Metallix dans la figure de Darky (lourd), projeté')
        hx = DK.x - 12; hy = DK.y + kit.hauteur_debout(DK) * 0.78
        white(1)
        cam.free()
        z2 = zr * 2.0
        coupe('24c contact (coupe ×2)', hx + 6, hy - 6, z2, hc=hy, plan='action')
        D.hitstop(7)
        secousse(60, 9, 0.7)
        teinte(DK, 'qqrqrq')                                   # le blanc est déjà sur l'image du contact
        u = U()
        D.fx('s05_lueur', 9, 'under', x=DK.x + 20, y=hy - 4, d=0, r=60, color=(40, 150, 255), gain=0.5, fadeout=4)
        D.fx('hit', 8, 'over', x=hx, y=hy, r=0.085 * u, scheme='red', ang=0, n=11, streaks=8)
        D.fx('sparks', 14, 'over', x=hx, y=hy, n=16, speed=0.022 * u, scheme='fire', ang=0, spread=50, g=0.0012 * u)
        D.fx('lines_r', 7, 'screen', delay=1, x=hx, y=hy, n=52, inner=0.3, alpha=0.6, fadeout=5)
        D.fx('smear', 6, 'over', x=M.x + 18, y=hy, r=0.10 * u, w=0.03 * u, a0=150, a1=20, scheme='purple', face=1, alpha=0.8)
        sfx('combat/coups/coup_poing_tres_lourd_02', 1.0, coup=3, at=DK)
        sfx('combat/metal/metal_coup_03', 0.7, at=DK)
        sfx('voix/combat_hommes/coup_recu_homme_03', 0.6, at=DK)
        yield 7
        # PROJECTION suivie par la caméra (1,8 H, glissade, traînée de poussière)
        # Darky glissera jusqu'aux pieds de Sasaki, sans le traverser (calculé avant de lancer les animations)
        x_land = min(contact_x(SA, p_, DK, 'a_terre', side=-1, lo=1) for p_ in ('recule_effraye', 'accroupi_attentif',
                                                                         'honteux_tete_basse')) - 6.0
        SA.pose(POSE_APRES['sasaki'])
        cam.free()
        zf = 4.6
        coupe('24d Darky projeté', DK.x + 70, cadre(DK, zf, pieds=0.84)[1], zf, plan='action')
        cam.follow(DK, z=zf, sp=0.45, offx=20, offy=0)
        DK.play('projete', fps=10, loop='once')
        DK.air = True
        x_fly = min(x_hit + 150.0, x_land - 36.0)
        print(f'  [s05] Darky : contact {x_hit:.1f}, vol -> {x_fly:.1f}, glisse -> {x_land:.1f}')
        D.go(D.move(DK, x=x_fly, dur=10, e='out', arc=22))
        DK.trail_n = 3; DK.trail_alpha = 0.35
        D.fx('lines_d', 12, 'screen', ang=0, n=22, speed=320, len=600, alpha=0.3, color=(240, 236, 230), fadeout=5)
        sfx('combat/whoosh/whoosh_rapide_06', 0.7, at=DK)
        yield 10
        DK.air = False; DK.trail_n = 0
        DK.pose('a_terre')
        sfx('combat/chutes/chute_corps_sol_03', 0.9, at=DK, coup=2)
        sfx('combat/chutes/glissade_terre_04', 0.7, f=D.f + 1, at=DK)
        D.fx('puff', 16, 'over', x=DK.x, y=0, kind='dust_l', scale=1.1, vx=0.6)
        glisse(DK, x_land, 14, e='out3')
        D.decal('dirt', x_fly + 10, 0.0, 26)
        de.feuilles(D, 40, DK.x, 4, 0, n=10, souffle=2.6, vent=0.8, chute=0.3, etendue=(20, 4, 20), lumiere='nuit', vue='cour')
        cam.shake(14, 6)
        yield 16
        cam.free()

        # ---------------------------------------------------------- 25. SCANNER : Sasaki, à côté de Darky à terre
        SA.pose('accroupi_attentif')
        scanner(SA, 62, 'MENACE : AUCUNE', lock_at=8, start=(-150.0, 100.0),
                msg=dict(text='COMPTE DÉCONNECTÉ', mode='analyse', t_switch=24, then='ACCÈS FOURNI PAR CE MEMBRE. MERCI.',
                         stable_at=30, t0=14))
        sfx('tech/bips/gache_electrique_02', 0.25, f=D.f + 38, dur=0.4, fo=0.1)
        yield 62

        # ---------------------------------------------------------- 26. GP Sasaki : il baisse la tête (personne ne rit)
        SA.pose('honteux_tete_basse')
        kp(kit.gros_plan, SA, taille=0.7, duree=50, label='26 GP Sasaki baisse la tête', pousse=1.03)
        fiche(SA, 'MENACE : AUCUNE', [('COMPTE DÉCONNECTÉ', '#ffe2dc', False), ('ACCÈS FOURNI PAR CE MEMBRE.', '#ff6a50', False),
                                      ('MERCI.', '#ff6a50', False)], n=50, scale=0.78, y=0.13)
        sfx('ambiance/coeur/battement_coeur_lent_01', 0.45, dur=1.8, fo=0.4)
        yield 50

        # ---------------------------------------------------------- 27. tout le monde se tourne vers Sasaki
        DK.pose('assis_par_terre'); DK.face = -1
        E.pose('regarde_en_bas'); I.pose('yeux_fermes'); K.pose('tete_baissee_triste')
        LU.pose('tete_baissee_yeux_fermes'); AS.pose('regard_baisse'); HA.pose('yeux_fermes')
        kp(kit.plan_groupe, DK, SA, AS, LU, duree=50, label='27 silence autour de Sasaki', pousse=1.02)
        yield 50

        # ---------------------------------------------------------- 28. « J'ai lu tous vos messages. »
        M.face = -1; M.pose('face_tete_basse')
        kp(kit.gros_plan, M, duree=120, label='28 GP Metallix', pousse=1.035)
        yield 2
        yield kit.replique(D, 'metallix', "J'ai lu tous vos messages.")

        # ---------------------------------------------------------- 29. « Même ceux que vous avez supprimés. » sur Evan et Ink
        E.pose('choque'); I.pose('bras_croises')
        kp(kit.plan_a_deux, E, I, duree=120, label='29 Evan et Ink écoutent', pousse=1.03)
        yield kit.replique(D, 'metallix', 'Même ceux que vous avez supprimés.', pos='bas')

        # ---------------------------------------------------------- 30. « …Même ceux de 2 h du mat ? »
        K.face = 1; K.pose('gene_se_gratte_la_tete')
        kp(kit.gros_plan, K, duree=120, label='30 GP Erzo', pousse=1.03)
        yield 1
        yield kit.replique(D, 'erzo', '…Même ceux de 2 h du mat ?', pose='gene_se_gratte_la_tete')

        # ---------------------------------------------------------- 31. il fond sur Erzo en 5 images
        M.face = -1; M.pose('neutre')
        zm = 0.6 * H / kit.hauteur_debout(M)
        cx, cy = cadre(M, zm, sx=0.5, pieds=0.88)
        coupe('31 Metallix disparaît', cx, cy, zm, plan='action')
        S.thrusters(M, 6, power=1.8, ang=0, fadein=1)
        sfx('combat/whoosh/dash_ultra_rapide_03', 0.9, at=M)
        sfx('tech/propulseurs/jet_air_comprime_04', 0.7, at=M)
        yield 3
        M.play('fonce_en_vol', fps=20, loop='once', air=True)
        M.trail_n = 4; M.trail_alpha = 0.45
        D.go(D.move(M, x=M.x - 120, y=26, dur=3, e='in'))
        D.fx('lines_d', 3, 'screen', ang=0, n=30, speed=500, len=900, alpha=0.5, color=(255, 250, 245))
        yield 3
        # arrivée nez à nez (contact sans traverser : 2 unités d'air)
        M.trail_n = 0
        x_stop = contact_x(K, 'gene_se_gratte_la_tete', M, 'vol_tete_basse', side=+1, lo=1) + 2.0
        M.x, M.y = x_stop + 70, 26
        M.pose('fonce_en_vol', k=1); M.air = True
        za2 = None
        kp(kit.plan_a_deux, K, M, duree=120, label='31b nez à nez', pousse=1.03)
        K.pose('gene_se_gratte_la_tete')
        M.trail_n = 4; M.trail_alpha = 0.45
        D.go(D.move(M, x=x_stop, y=8, dur=4, e='out3'))
        S.thrusters(M, 12, power=1.5, ang=0, fadein=1, fadeout=6)
        D.fx('streak', 5, 'over', x=x_stop + 120, y=40, x2=x_stop + 10, y2=36, w=6, scheme='purple')
        yield 4
        M.trail_n = 0; M.pose('vol_tete_basse')
        K.pose('garde_profil_b')
        cam.shake(16, 6); cam.punch(0.05)
        de.feuilles(D, 40, (K.x + M.x) / 2, 30, 0, n=14, souffle=3.0, vent=-1.0, chute=0.25, etendue=(16, 20, 20), lumiere='nuit', vue='cour')
        sfx('tech/propulseurs/jet_air_comprime_02', 0.7, at=M)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.5, at=M)
        sfx('voix/generique/surprise_homme_02', 0.5, at=K)
        yield 6
        yield kit.replique(D, 'metallix', 'Surtout ceux-là.', pos='bas')

        # ---------------------------------------------------------- 32. « Joyeux anniversaire. » : tir dans le tableau
        M.face = 1; M.pose('tir_canon_bras', k=0); M.y = 0; M.air = False
        M.x = K.x + 62
        z32 = 3.0
        d32 = kit.duree_lecture('Joyeux anniversaire.')
        coupe('32 Joyeux anniversaire', M.x + 70, (0.86 - 0.5) * H / z32 + 18, z32, hc=60, plan='large', pousse=1.08, duree=d32 + 12)
        kit.replique(D, 'metallix', 'Joyeux anniversaire.', pos='haut')
        yield max(6, d32 - 22)                       # le bras se lève sur la fin de la phrase ; le tir part juste après
        M.play('tir_canon_bras', fps=8, loop='once')
        sfx('tech/servos/mecanisme_robot_03', 0.6, at=M)
        sfx('tech/lasers/grand_ressort_tension_02', 0.4, f=D.f + 10, at=M)
        yield 26
        x0, x1, y0, y1 = kit.bbox(M)
        bouche = (x1 - 3.0, y0 + (y1 - y0) * 0.70, 0.0)
        D.fx('s05_lueur', 12, 'over', x=bouche[0], y=bouche[1], d=0, r=16, color=(220, 220, 255), gain=1.0, fadeout=4)
        D.fx('s05_rayon', 9, 'over', a=bouche, b=TABLEAU, vue='general', w=26, grow=2, fade=4)
        sfx('tech/lasers/blaster_ressort_07', 0.9, at=M)
        sfx('tech/lasers/decharge_electrique_hp_01', 0.7)
        yield 2
        # ---- le tableau explose (coup lourd sur le décor : coupe ×2 + 1 blanc, arrêt, secousse, éclats)
        white(1)
        z32b = 7.0
        coupe('32b le tableau explose', TABLEAU[0], 96, z32b, hc=96, plan='insert')
        D.decal('mur_cratere', TABLEAU[0], TABLEAU[1], 34)
        D.decal('mur_fissure', TABLEAU[0] + 10, TABLEAU[1] - 4, 64)
        D.hitstop(6)
        secousse(60, 9, 0.7)
        kit.impact(D, M, 'tableau', 3, 'tir de canon dans le tableau « BON ANNIV\' LE SERVEUR ! »')
        for i, (k_, ox, oy) in enumerate((('fire_xl', 0, 0), ('fire_l', -18, 8), ('smoke_l', 16, 10), ('fire_m', 10, -10))):
            D.fx('puff', 24, 'over', x=TABLEAU[0] + ox, y=TABLEAU[1] + oy, d=TABLEAU[2], kind=k_, scale=1.2, vy=0.4, delay=i)
        D.fx('debris', 34, 'over', x=TABLEAU[0], y=TABLEAU[1], d=TABLEAU[2] - 10, n=30, speed=4.5, ang=-90, spread=200, pal='dark', size=1.1, g=0.25)
        D.fx('sparks', 20, 'over', x=TABLEAU[0], y=TABLEAU[1], d=TABLEAU[2] - 10, n=30, speed=4.0, scheme='fire', ang=-90, spread=220, g=0.15)
        D.fx('s05_lueur', 30, 'over', x=TABLEAU[0], y=TABLEAU[1], d=TABLEAU[2], r=60, color=(40, 140, 255), gain=0.9, fadeout=14)
        de.feuilles(D, 40, TABLEAU[0], TABLEAU[1] - 10, TABLEAU[2] - 20, n=16, souffle=3.5, vent=0.0, chute=0.5, etendue=(40, 20, 10), lumiere='nuit', vue='cour')
        sfx('puissance/explosions/explosion_moyenne_05', 1.0, coup=3)
        sfx('puissance/debris/eclats_ceramique_02', 0.6, f=D.f + 2)
        sfx('puissance/feu/crepitement_03', 0.5, f=D.f + 10, dur=1.6, fo=0.5)
        sfx('ambiance/papier/papier_froisse_02', 0.5, f=D.f + 6)
        yield 24

        # ---------------------------------------------------------- 33. « C'est le dernier. »
        M.pose('tir_canon_bras', k=3)
        kp(kit.gros_plan, M, duree=90, label='33 GP Metallix', pousse=1.04)
        yield 2
        n33 = kit.replique(D, 'metallix', "C'est le dernier.", pose='main_tendue_tete_basse')
        yield n33 - 4

        # ---------------------------------------------------------- 34. Ashura se téléporte devant lui
        x_as = contact_x(M, 'main_tendue_tete_basse', AS, 'garde_prete', side=+1, lo=1) + 26.0
        AS.x, AS.face = x_as, -1
        M.pose('main_tendue_tete_basse')
        z34 = 0.62 * H / kit.hauteur_debout(M)
        cx, cy = (M.x + AS.x) / 2, (0.88 - 0.5) * H / z34
        coupe('34 Ashura apparaît', cx, cy, z34, plan='deux', pousse=1.03, duree=30)
        AS.play('chaos_control_reapparition_sol', fps=14, loop='once')
        D.fx('ring', 10, 'over', x=AS.x, y=40, r0=4, r1=70, flat=1.0, width=3.0, alpha=0.9, color=(40, 30, 230))
        D.fx('bolt', 8, 'over', x=AS.x, y=40, r=40, n=5, scheme='red', alpha=0.9)
        D.fx('flash', 2, 'screen', color=(30, 20, 120), alpha=0.35)
        cam.shake(10, 6)
        sfx('puissance/teleportation/apparition_claque_01', 0.9, at=AS)
        sfx('puissance/teleportation/teleport_whoosh_02', 0.6, at=AS)
        yield 14
        AS.pose('garde_prete')
        yield 10

        # ---------------------------------------------------------- 35. « Tant que le staff est là, tu touches à rien. »
        kp(kit.champ, AS, M, duree=110, label='35 champ Ashura (amorce Metallix)', pousse=1.03)
        yield 2
        n35 = kit.replique(D, 'ashura', 'Tant que le staff est là, tu touches à rien.', pose='pointe_du_doigt', apres='garde_prete')
        yield n35 - kit.PAUSE_DIALOGUE - 22          # Luna déboule sur la fin de sa phrase

        # ---------------------------------------------------------- 35b. Luna le rejoint en 6 images, la flamme s'allume
        x_lu = max(AS.x + 44.0, contact_x(AS, 'garde_prete', LU, ('derape', 2), side=+1, lo=1) + 12.0)
        LU.visible = True; LU.face = -1; LU.pose('en_garde'); LU.x = x_lu
        kp(kit.plan_a_deux, AS, LU, duree=56, label='35b Luna rejoint Ashura', pousse=1.03)
        z35 = cam.z
        LU.x = x_lu + 0.62 * W / z35                               # hors champ à droite
        LU.play('sprint', fps=20, loop='loop'); LU.trail_n = 4; LU.trail_alpha = 0.45
        D.go(D.move(LU, x=x_lu + 10.0, dur=6, e='out'))
        D.fx('lines_d', 6, 'screen', ang=0, n=28, speed=480, len=860, alpha=0.42, color=(255, 236, 220), fadeout=3)
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.85, at=LU)
        yield 6
        LU.trail_n = 0
        LU.play('derape', fps=14, loop='once')
        glisse(LU, x_lu, 5)
        sfx('combat/chutes/glissade_pierre_03', 0.55, at=LU, dur=0.5, fo=0.15)
        cam.shake(8, 4)
        yield 8
        LU.play('allume_flamme_main', fps=8, loop='once')
        yield 3
        sfx('puissance/feu/souffle_flamme_02', 0.75, at=LU)
        sfx('puissance/feu/crepitement_04', 0.35, at=LU, dur=2.4, fi=0.1, fo=0.6)
        x0, x1, y0, y1 = kit.bbox(LU)
        D.fx('s05_lueur', 160, 'over', x=x0 + (x1 - x0) * 0.80, y=y0 + (y1 - y0) * 0.66, d=0, r=11, color=(30, 120, 255),
             gain=0.5, fadein=4, fadeout=10, pulse=0.15)          # la flamme est sur la main arrière (planche)
        yield 3
        LU.play('flamme_main_boucle', fps=10, loop='loop')
        yield 36

        # ---------------------------------------------------------- 36. Metallix tourne la tête vers eux
        kit._annule_triche(D)
        M.face = 1; M.pose('tourne_la_tete', k=0)
        kp(kit.gros_plan, M, taille=1.6, tete=0.14, duree=46, label='36 TGP Metallix tourne la tête', pousse=1.05)
        yield 14
        M.pose('tourne_la_tete', k=1)
        S.eyes(M, 1.0, 3, streak=0.8)
        sfx('tech/servos/servo_moyen_45deg', 0.6, at=M)
        sfx('puissance/charge/descente_puissance_02', 0.5)
        yield 30

        # ---------------------------------------------------------- 37. le face-à-face : il se met en griffes, les yeux flambent
        M.pose('menace_griffes')
        kp(kit.plan_groupe, M, AS, LU, marge=0.05, duree=58, label='37 face-à-face', pousse=1.06)
        yield 12
        M.pose('menace_griffes_regard_noir')
        S.eyes(M, 1.5, 2, streak=1.0)
        S.thrusters(M, 10, power=0.9, ang=-90, fadein=1, fadeout=6)
        cam.shake(14, 8); cam.punch(0.04)
        D.fx('puff', 18, 'under', x=M.x, y=0, kind='dust_l', scale=1.0)
        sfx('combat/metal/metal_grave_02', 0.95, at=M)
        sfx('puissance/grondements/grondement_sol_02', 0.8)
        sfx('tech/propulseurs/jet_air_comprime_02', 0.45, at=M)
        yield 30
        D.glitch(3, 0.8)
        sfx('tech/glitch/interference_hf_06', 0.5, dur=0.5, fo=0.2)
        yield 14
        D.glitch(2, 1.0)
        yield 2
        TL['fin_main'] = D.f
        yield D.N

    D.run(main())
    fb = TL['souffle']                                   # la musique entre sur le souffle (montée du morceau à 47,8 s)
    D.kit['musique'].update(debut_s=MUS_T - fb / FPS, cles=[(0, -60), (fb - 1, -60), (fb, 0)])
    return D


def rythme(D):
    """mesures : coupes/min, contacts/s (impacts notés), plus long plan, images blanches"""
    tl = D.kit['tl']
    cs = sorted(c['image'] for c in tl['coupes'])
    dur = D.N / FPS
    plans = [b - a for a, b in zip(cs, cs[1:] + [D.N])]
    r = dict(duree_s=round(dur, 2), coupes=len(cs), coupes_par_min=round(len(cs) / dur * 60, 1),
             plan_moyen_s=round(sum(plans) / len(plans) / FPS, 2), plan_max_s=round(max(plans) / FPS, 2),
             contacts=len(tl['impacts']), contacts_par_s=round(len(tl['impacts']) / dur, 3),
             blancs=len(tl.get('blancs', [])), fin_main=tl.get('fin_main'))
    tl['rythme'] = r
    print('  rythme :', json.dumps(r, ensure_ascii=False))
    return r


def build_final():
    D = build()
    rythme(D)
    return D


if __name__ == '__main__':
    kit.run(build_final, NOM, fondu=(8, 0), titre='scène 5 « Bienvenue »')
