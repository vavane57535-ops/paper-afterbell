"""s31 — « Pardon » (#0–38) : Super Evan, seul dans l'espace profond, accumule l'énergie pour se faire exploser ; le
dispositif anti-raid l'avertit ; il ferme les yeux. Narration sur des souvenirs (couronne d'Hanane, premiers membres,
premiers RP, rires, Luna, Ink, Erzo, Ashura, Chann, Darky, Sasaki, Hanane, Itsu, notifications de départ), l'aura blanchit,
tout devient noir, silence ; puis des petites lumières portant les visages des membres apparaissent dans le noir
(Chann, Darky, Sasaki, Itsu, puis beaucoup d'autres) et l'obscurité se dissipe.

Lieux : espace (profond) -> souvenirs (memoire / cour / reunion) -> espace -> memoire (noir, vide) -> memoire (espace).
Musique imposée : assets/music/film2/dont_lose_hope.mp3, qui commence À 0 s au #28 (« quand il fait noir ») ; avant : pas de
musique (ambiance spatiale, cœur, souffle). s32 la reprend là où s31 s'arrête (voir le [calage] imprimé en fin de build).
Gros plans d'Evan les yeux fermés : portraits r103_* d'evan2 recolorés en or (peau « s31_or », comme s32).
Membres sans planche : figurants fond1..fond6 reteintés + avatars ronds dans les lumières.

  python3 -I scenes2/s31_pardon.py [build | png [images…]]   -> out/film2/s31.mp4
"""
import os, sys, colorsys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, sprites
from engine import fx as _fx, fx2 as X2
from engine.gfx import W, H, fill_poly, over_pm, hexc

FPS = 30
MUS = 'assets/music/film2/dont_lose_hope.mp3'
BLANC = (255, 255, 255)
CLAVIER = 'tech/clavier/clavier_lent_01'
COUL = ('#7fd8ff', '#ffd36a', '#ff8ad8', '#8affb0', '#b49cff', '#ffffff', '#ffa45a', '#6ab8ff')


# ================================================================================================ peau dorée des portraits
def _peau_or():
    pts = [(0.25, (120, 54, 4)), (0.36, (178, 94, 10)), (0.58, (228, 152, 26)), (0.72, (250, 198, 48)), (0.90, (255, 236, 140)),
           (1.0, (255, 250, 214))]

    def ramp(v):
        if v <= pts[0][0]: return pts[0][1]
        for (a0, c0), (a1, c1) in zip(pts, pts[1:]):
            if v <= a1:
                u = (v - a0) / (a1 - a0)
                return tuple(int(round(c0[i] + (c1[i] - c0[i]) * u)) for i in range(3))
        return pts[-1][1]
    sh = sprites.sheet('evan2'); m = {}
    for g in ('r103_7', 'r103_10', 'r103_12'):
        im = sh.frame(g, sh.faces).rgba
        for c in np.unique(im[im[..., 3] > 0][:, :3], axis=0):
            r, gg, b = (int(v) for v in c)
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, gg / 255.0, b / 255.0)
            if 195 <= h * 360 <= 248 and s >= 0.5: m[(r, gg, b)] = ramp(v)
            elif 120 <= h * 360 <= 150 and s >= 0.8: m[(r, gg, b)] = (196, 26, 34)
    return m


sprites.SKINS['s31_or'] = _peau_or()


# ================================================================================================ effets de la scène
@_fx.fx('r_s31_couronne')
def _couronne(dst, cam, age, dur, seed, p):
    """la couronne de propriétaire passe d'une tête à l'autre (arc), avec un halo doré. p : a=(x, y), b=(x, y), vol (images)"""
    u = min(1.0, max(0.0, (float(age) - p.get('attente', 0)) / float(p.get('vol', 40))))
    u = u * u * (3 - 2 * u)
    (xa, ya), (xb, yb) = p['a'], p['b']
    x = xa + (xb - xa) * u; y = ya + (yb - ya) * u + 14.0 * np.sin(np.pi * u)
    sx, sy = cam.w2s(x, y)
    s = cam.z * 0.42
    al = min(1.0, float(age) / 6.0)
    X2._sglow(dst, sx, sy - 8 * s, 34 * s, None, (90, 200, 255), 0.6 * al, p=1.6)
    pts = np.array([(0, 18), (0, 4), (7, 11), (13, 0), (19, 11), (26, 4), (26, 18)], np.float32) - np.array([13, 18], np.float32)
    pts = pts * s + np.array([sx, sy], np.float32)
    fill_poly(dst, pts, hexc('#f0b232'), al)
    for k in (0, 3, 6):
        cv2.circle(dst, (int(pts[k][0]), int(pts[k][1])), max(1, int(2.2 * s)), (200, 245, 255), -1, cv2.LINE_AA)


@_fx.fx('r_s31_lumieres')
def _lumieres(dst, cam, age, dur, seed, p):
    """petites lumières dans le noir, chacune avec un visage (avatar rond) : p['lums'] = [(x, y, cle, t0, couleur, taille)]"""
    age = float(age)
    fo = float(p.get('fo_t', 10 ** 9))
    gfo = max(0.0, 1.0 - (age - fo) / 30.0) if age > fo else 1.0
    for k, (x, y, who, t0, col, taille) in enumerate(p['lums']):
        a = (age - t0) / 14.0
        if a <= 0: continue
        a = min(1.0, a) * gfo
        flott = np.sin(age * 0.05 + k * 1.7) * 2.0
        sx, sy = cam.w2s(x, y + flott)
        r = taille * cam.z
        c3 = X2._c3(col)
        puls = 1.0 + 0.08 * np.sin(age * 0.11 + k)
        X2._sglow(dst, sx, sy, r * 2.6 * puls, None, c3, 0.75 * a, p=1.5)
        d = int(max(10, r * 1.6))
        if d > 18 and who:
            pm = ui.avatar_pm(who, d, '#1e1f22')
            over_pm(dst, pm, int(sx - d / 2), int(sy - d / 2), opacity=min(1.0, a))
            cv2.circle(dst, (int(sx * 4), int(sy * 4)), int((d / 2 + 2) * 4), tuple(float(v) for v in c3), 8, cv2.LINE_AA, 2)
        else:
            cv2.circle(dst, (int(sx), int(sy)), max(1, int(r * 0.35)), (255, 255, 255), -1, cv2.LINE_AA)


# ================================================================================================ la scène
def build(duree=90.0):
    D, S = kit.scene(duree, vue='r2:espace:profond', lumiere='espace')
    F = film2.Film(D, 31)
    EV = F.acteur('Evan', x=0, face=1, cle='superevan', pose='vol_immobile')
    EV.shadow = False
    EP = S.add('evan2', x=0, face=1, name='evan_portrait', visible=False); EP.skin = 's31_or'; EP.shadow = False
    EP.raw('r103_7')
    # souvenirs : Evan « normal » (bleu) + les autres
    ME = S.add('evan2', x=0, face=1, name='evan_souvenir', visible=False)
    P = {k: S.add(k, x=0, face=1, name=f'{k}_souvenir', visible=False)
         for k in ('hanane', 'erzo', 'darky', 'sasaki', 'luna', 'ink', 'ashura', 'chann', 'itsu')}
    FIG = []
    for k, (cle, mul) in enumerate((('fond1', (0.85, 0.9, 1.0)), ('fond3', (1.0, 0.85, 0.9)), ('fond5', (0.85, 1.0, 0.95)),
                                    ('fond2', (0.9, 0.95, 0.85)), ('fond4', (1.0, 0.92, 0.82)), ('fond6', (0.88, 0.88, 1.0)))):
        a = S.add(cle, x=0, face=1, name=f'membre{k}', visible=False); a.mul = mul; FIG.append(a)
    TOUS = [EV, EP, ME] + list(P.values()) + FIG

    def nom(a, *noms):
        for n in noms:
            if a.sh.cat.has(n): return n
        return noms[-1]

    def montre(*acts):
        for a in TOUS: a.visible = False
        for a in acts: a.visible = True; a.alpha = 1.0

    LIEU = dict(fx=[])

    def garde(e):
        e['keep'] = True; LIEU['fx'].append(e); return e

    def vide(n=0):
        for e in LIEU['fx']:
            e['keep'] = False; D.stop_fx(e, n)
        LIEU['fx'] = []

    def souvenir(decor, lum, qui, etat='normal', plan=None, n=None):
        """vignette-souvenir : décor + persos posés [(acteur, x, face, pose)] ; flash blanc doux à la coupe"""
        vide()
        decor2.pose(D, decor, lumiere=lum, etat=etat)
        for a in TOUS: a.visible = False
        for a, x, face, pose in qui:
            a.warp(x, 0.0); a.d = 0.0; a.face = face; a.visible = True; a.alpha = 1.0
            if isinstance(pose, tuple): a.play(nom(a, *pose[0].split('|')), fps=pose[1], loop='once')
            else: a.pose(nom(a, *pose.split('|')))
        xs = [q[1] for q in qui]
        if plan == 'deux' and len(qui) == 2: kit.plan_a_deux(D, qui[0][0], qui[1][0], duree=n, pousse=1.04)
        elif plan == 'gros': kit.gros_plan(D, qui[0][0], duree=n, pousse=1.04)
        else:
            cx = (min(xs) + max(xs)) / 2.0
            kit.plan_large(D, cx, z=min(6.0, W * 0.62 / (max(xs) - min(xs) + 90.0)), pieds=0.78, duree=n, pousse=1.05)
        D.fx('flash', 8, 'screen', color=BLANC, alpha=0.5, curve='out')

    def portrait(gk, cote=0.62, duree=150):
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        montre(EP); EP.raw(gk); EP.warp(0.0, -20.0)
        x0, x1, y0, y1 = kit.bbox(EP)
        z = 0.84 * H / max(1.0, y1 - y0)
        cx = (x0 + x1) / 2 - (cote - 0.5) * W / z
        cy = (y0 + y1) / 2 - 0.05 * H / z
        D.kit['sx_parle'] = cote; D.kit['cadre'] = EP
        kit._coupe(D, 'gros', 'portrait doré', cx, cy, z, (y0 + y1) / 2, duree, True, 1.035)

    def espace(aura='or', intens=1.0):
        vide()
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        montre(EV); EV.warp(0.0, 0.0); EV.d = 0.0
        h = EV.sh.stand_h * 1.7
        garde(D.fx('r_aura', 100000, 'under', attach=EV, h=h, l=h * 0.4, couleur=aura, intensite=intens))

    def main():
        mus_cles = []
        # ================================================================ #0 : il accumule l'énergie
        espace('or', 0.9)
        EV.face = 1; EV.pose('vol_immobile')
        kit._coupe(D, 'large', 'Evan seul dans l\'espace', 0.0, EV.y + 20.0, 3.6, 30.0, 150, True, 1.06)
        kit.sfx(D, 'puissance/vent/vent_continu_03', 0.18, dur=50.0, fi=1.0, fo=3.0)
        yield 40
        EV.play('charge_poings_serres', fps=8, loop='once')
        kit.sfx(D, 'puissance/charge/montee_puissance_03', 0.5)
        kit.sfx(D, 'puissance/charge/aura_03', 0.35, dur=6.0, fi=0.5, fo=1.5)
        D.cam.shake(3, 60)
        h = EV.sh.stand_h * 2.4
        garde(D.fx('r_aura', 100000, 'under', attach=EV, h=h, l=h * 0.5, couleur='or',
                   intensite=[(0, 0.2), (40, 1.2), (100000, 1.2)]))
        decor2.lumiere(D, EV.x, EV.y + 20, '#ffd36a', 1.0, 300.0, 80)
        kit._coupe(D, 'moyen', 'l\'aura s\'étend', EV.x, EV.y + 22, 6.0, 30.0, 140, True, 1.05)
        yield 70
        # ================================================================ #1–2 : avertissements du dispositif
        kit.sfx(D, 'tech/bips/erreur_instrument_01', 0.55)
        F.info('DISPOSITIF ANTI-RAID', F.texte(1), style='alerte', pos='haut', dur=150, slot=0)
        yield 55
        kit.sfx(D, 'tech/bips/erreur_instrument_02', 0.55)
        F.info('DISPOSITIF ANTI-RAID', F.texte(2), style='alerte', pos='haut', dur=100, slot=1)
        yield 60
        # ================================================================ #3 : il ignore les avertissements
        EV.pose(nom(EV, 'poings_serres', 'neutre'))
        kit.gros_plan(D, EV, taille=0.95, duree=70)
        kit.sfx(D, 'puissance/charge/aura_05', 0.35)
        yield 60
        # ================================================================ #4 : vue rapprochée, il ferme lentement les yeux
        portrait('r103_10', duree=120)
        garde(D.fx('r_lueur', 100000, 'under', x=EP.x + 4, y=EP.y + 44, r=70.0, couleur='or', intensite=0.45, sol=False))
        kit.sfx(D, 'ambiance/coeur/battement_coeur_lent_01', 0.45, dur=4.0, fi=0.3, fo=1.0)
        yield 50
        EP.raw('r103_7')
        yield 34
        # ================================================================ #5 « Bon... »
        yield from F.L(5, pause=24)
        # ================================================================ #6 : la couronne passe d'Hanane à Evan ; premiers membres
        HN = P['hanane']
        souvenir('memoire', 'espace', [(HN, -26, 1, 'neutre_poings_sur_hanches'), (ME, 26, -1, 'surprise')], plan='deux', n=150)
        kit.sfx(D, 'puissance/teleportation/magie_resonance_01', 0.4)
        yield 20
        _, _, _, ha = kit.bbox(HN); _, _, _, me = kit.bbox(ME)
        garde(D.fx('r_s31_couronne', 100000, 'over', a=(HN.x, ha + 3), b=(ME.x, me + 3), vol=50, attente=0))
        kit.sfx(D, 'puissance/teleportation/magie_scintille_02', 0.5)
        yield 56
        ME.pose(nom(ME, 'main_sur_la_tete'))
        HN.pose(nom(HN, 'fiere_yeux_fermes_bras_ecartes', 'neutre_poings_sur_hanches'))
        kit.sfx(D, 'tech/notifications/cloche_verre_01', 0.4)
        yield 40
        # premiers membres qui arrivent
        kit.plan_large(D, 20.0, z=6.0, pieds=0.80, duree=200, pousse=1.05)
        for k, (a, x, face) in enumerate(((FIG[0], -110, 1), (FIG[1], 105, -1), (FIG[2], 150, -1))):
            a.warp(x, 0.0); a.d = 20.0 + 15 * k; a.face = face; a.visible = True; a.alpha = 0.0
            a.pose(nom(a, 'salue', 'neutre_profil', 'idle'))

            def entre(a=a, k=k):
                yield 10 + 16 * k
                kit.sfx(D, 'tech/notifications/pop_instrument_01', 0.4)
                for j in range(1, 13):
                    a.alpha = j / 12.0
                    yield 1
            kit.maintenant(D, entre())
        yield 50
        # ================================================================ #7
        yield from F.L(7, pause=16)
        # ================================================================ #8 : premiers événements, premiers RP, premières conversations
        DK, CH, SA = P['darky'], P['chann'], P['sasaki']
        souvenir('cour', 'dore', [(DK, -70, 1, 'salut_chapeau'), (CH, 0, 1, 'joie_face'), (ME, 70, -1, 'rire')], n=110)
        kit.sfx(D, 'ambiance/rires/gloussements_groupe_01', 0.18, dur=3.5, fi=0.3, fo=1.0)
        yield 70
        # ================================================================ #9 (en fond) : réunion, premiers RP
        n9 = F.bg(9, pause=16)
        yield 10
        souvenir('reunion', 'int_soir', [(ME, -60, 1, 'index_en_l_air'), (SA, 0, -1, 'de_face_joie'),
                                         (HN, 60, -1, 'victoire_cornes_du_diable')], n=n9 // 2)
        yield n9 // 2 - 10
        souvenir('cour', 'jour', [(DK, -40, 1, 'bras_au_ciel'), (ME, 40, -1, 'pouce_leve')], plan='deux', n=n9 - n9 // 2)
        yield n9 - n9 // 2
        # ================================================================ #10 : rires avec Erzo, Darky et Sasaki
        ER = P['erzo']
        souvenir('cour', 'jour', [(ER, -100, 1, 'content_yeux_fermes'), (ME, -35, 1, 'rire'), (DK, 35, -1, 'rire_fixe'),
                                  (SA, 100, -1, 'de_face_joie')], n=110)
        kit.sfx(D, 'ambiance/rires/gloussements_groupe_01', 0.25, dur=3.5, fi=0.2, fo=1.0)
        yield 80
        # ================================================================ #11
        yield from F.L(11, pause=16)
        # ================================================================ #12 : Luna lui reproche son absence à une réunion
        LU = P['luna']
        souvenir('reunion', 'int_soir', [(LU, -28, 1, 'pointe_du_doigt'), (ME, 28, -1, 'gene')], plan='deux', n=60 + F.duree(13))
        yield 50
        # ================================================================ #13
        yield from F.L(13, pause=16)
        # ================================================================ #14 : Ink et Evan travaillent ensemble sur le serveur
        IK = P['ink']
        souvenir('reunion', 'int_jour', [(IK, -28, 1, 'mains_ouvertes'), (ME, 28, -1, 'reflexion')], plan='deux', n=60 + F.duree(15))
        kit.sfx(D, CLAVIER, 0.3, dur=3.0, fo=0.8)
        yield 50
        # ================================================================ #15
        yield from F.L(15, pause=16)
        # ================================================================ #16 : Erzo, leurs combats et leurs disputes
        souvenir('cour', 'crepuscule', [(ER, -30, 1, 'neutre_garde_profil'), (ME, 30, -1, 'garde')], plan='deux', n=60)
        kit.sfx(D, 'combat/coups/coup_poing_moyen_03', 0.35)
        yield 40
        souvenir('cour', 'jour', [(ER, -28, 1, 'main_a_la_joue_dubitatif'), (ME, 28, -1, 'bras_croises')], plan='deux',
                 n=40 + F.duree(17))
        yield 30
        # ================================================================ #17
        yield from F.L(17, pause=16)
        # ================================================================ #18 : Ashura et Evan : discussions, provocations
        AS = P['ashura']
        souvenir('memoire', 'espace', [(AS, -28, 1, 'bras_croises'), (ME, 28, -1, 'rire_narquois')], plan='deux', n=60)
        yield 50
        # ================================================================ #19 (en fond) : Ashura baisse le regard
        n19 = F.bg(19, pause=18)
        yield n19 // 2
        AS.pose(nom(AS, 'regard_baisse', 'yeux_fermes_tete_basse'))
        kit.gros_plan(D, AS, taille=0.95, duree=n19 - n19 // 2, pousse=1.04)
        yield n19 - n19 // 2
        # ================================================================ #20 : Chann, Darky, Sasaki, Hanane, Itsu, les autres
        IT = P['itsu']
        for decor, lum, qui in (
                ('reunion', 'int_soir', [(CH, -540, 1, 'neutre')]),                       # Chann tard à son poste (protections)
                ('cour', 'jour', [(DK, 0, 1, 'pupitre_travaille')]),                       # Darky et ses machines
                ('cour', 'dore', [(SA, 0, 1, 'accroupi_main_levee')]),                     # Sasaki
                ('memoire', 'espace', [(HN, 0, -1, 'regard_en_coin')]),                    # Hanane
                ('reunion', 'int_soir', [(IT, 540, -1, 'neutre')])):                       # Itsu dans son coin
            souvenir(decor, lum, qui, plan='gros', n=48)
            kit.sfx(D, 'puissance/teleportation/magie_scintille_0' + str(3 + len(LIEU['fx']) % 3), 0.25)
            yield 48
        # ================================================================ #21 (en fond) : « Et tous les autres… »
        n21 = F.bg(21, pause=18)
        q = n21 // 3
        souvenir('memoire', 'espace', [(FIG[3], -150, 1, 'salue|neutre_profil|idle'), (FIG[0], -100, 1, 'salue|neutre_profil|idle'),
                                        (CH, -50, 1, 'joie_face'), (DK, 0, 1, 'rire_fixe'), (SA, 50, -1, 'de_face_joie'),
                                        (FIG[1], 100, -1, 'salue|neutre_profil|idle'), (FIG[4], 150, -1, 'salue|neutre_profil|idle')],
                 n=q)
        yield q
        souvenir('memoire', 'espace', [(ME, -30, 1, 'tete_baissee'), (ME, 30, 1, 'tete_baissee')][:1], n=n21 - q)
        yield n21 - q
        # ================================================================ #22 : notifications de départ
        souvenir('memoire', 'espace', [(ME, 0, 1, 'abattu')], n=60 + F.duree(23))
        kit.plan_large(D, 0.0, z=6.0, pieds=0.80, duree=60 + F.duree(23), pousse=1.06)
        for k, a in enumerate((FIG[2], FIG[5], FIG[4])):
            D.ui('notify', 150 - 25 * k, who=('fond3', 'fond6', 'fond4')[k], title='Membre', text='a quitté le serveur.',
                 role='membre', slot=k)
            kit.sfx(D, 'tech/notifications/pop_instrument_01', 0.4)
            yield 25
        yield 20
        # ================================================================ #23
        yield from F.L(23, pause=16)
        # ================================================================ #24 : l'aura prend une teinte blanche
        espace('or', 1.0)
        EV.pose('vol_immobile')
        kit._coupe(D, 'moyen', 'l\'aura blanchit', EV.x, EV.y + 22, 6.0, 30.0, 110, True, 1.06)
        kit.sfx(D, 'puissance/charge/montee_puissance_05', 0.45)
        yield 30
        vide(10)
        h = EV.sh.stand_h * 2.2
        garde(D.fx('r_aura', 100000, 'under', attach=EV, h=h, l=h * 0.5, couleur='blanc', intensite=[(0, 0.4), (30, 1.2), (100000, 1.2)]))
        decor2.lumiere(D, EV.x, EV.y + 20, '#ffffff', 1.0, 300.0, 70)
        D.flash(8, alpha=0.4)
        yield 60
        # ================================================================ #25
        portrait('r103_10', duree=60 + F.duree(25))
        garde(D.fx('r_lueur', 100000, 'under', x=EP.x + 4, y=EP.y + 44, r=80.0, couleur='blanc', intensite=0.5, sol=False))
        yield 14
        yield from F.L(25, acteur=None, pause=20)
        # ================================================================ #26 : il retient difficilement ses émotions
        EP.raw('r103_12')
        D.cam.to(80, 'io', z=D.cam.z * 1.07)
        kit.sfx(D, 'ambiance/coeur/battement_coeur_lent_01', 0.5, dur=3.0, fi=0.2, fo=0.8)
        yield 60
        # ================================================================ #27
        yield from F.L(27, acteur=None, pause=24)
        # ================================================================ #28 : les souvenirs disparaissent ; tout devient noir
        vide(20)
        decor2.pose(D, 'memoire', lumiere='noir', etat='vide')
        for a in TOUS: a.visible = False
        kit.plan_large(D, 0.0, z=4.0, pieds=0.8, duree=60)
        f28 = D.f
        D.mark('noir')
        mus_cles += [(f28, -16.0)]
        yield 60
        # ================================================================ #29
        yield from F.L(29, pause=10)
        # ================================================================ #30 : silence de plusieurs secondes
        yield 95
        # ================================================================ #31 : une petite lumière : le reflet de Chann ; Evan ouvre les yeux
        montre(EV); EV.warp(0.0, 0.0); EV.d = 0.0; EV.face = 1; EV.pose(nom(EV, 'face_camera', 'neutre'))
        h = EV.sh.stand_h * 1.6
        garde(D.fx('r_aura', 100000, 'under', attach=EV, h=h, l=h * 0.4, couleur='blanc', intensite=[(0, 0.0), (40, 0.45), (100000, 0.45)]))
        LUMS = [(-62, 70, 'chann', 0, '#7fd8ff', 13.0)]
        lum = garde(D.fx('r_s31_lumieres', 100000, 'under', lums=LUMS))
        kit.plan_large(D, -20.0, z=5.2, pieds=0.74, duree=120, pousse=1.05)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_01', 0.45)
        decor2.lumiere(D, -62, 70, '#7fd8ff', 0.6, 200.0, 120)
        mus_cles += [(D.f, -14.0)]
        yield 70
        EV.pose(nom(EV, 'regarde_en_haut', 'face_camera'))
        kit.gros_plan(D, EV, taille=0.9, duree=40 + F.duree(32))
        yield 30
        # ================================================================ #32 « ...Chann ? »
        yield from F.L(32, pause=14)
        # ================================================================ #33–35 : Darky, Sasaki, Itsu
        kit.plan_large(D, 0.0, z=4.0, pieds=0.72, duree=150, pousse=1.04)
        t_fx = lambda: D.now_s() - lum.get('t0s', lum['t0'])
        for x, y, who, col in ((70, 82, 'darky', '#ffa45a'), (-120, 40, 'sasaki', '#ffd36a'), (125, 30, 'itsu', '#b49cff')):
            LUMS.append((x, y, who, t_fx(), col, 13.0))
            D.fx_set(lum, lums=list(LUMS))
            kit.sfx(D, 'puissance/teleportation/magie_scintille_0' + str(2 + len(LUMS)), 0.45)
            yield 42
        mus_cles += [(D.f, -10.0)]
        # ================================================================ #36 : d'autres lumières, des visages familiers
        rs = np.random.RandomState(31)
        qui = ['fond1', 'fond2', 'fond3', 'fond4', 'fond5', 'fond6', None, None, 'fond2', 'fond5', None, 'fond1', None, None, None,
               'fond3', None, None, 'fond6', None, 'fond4', None, None, None]
        t0 = t_fx()
        for k, w in enumerate(qui):
            ang = rs.rand() * 6.283; rr = 150 + rs.rand() * 230
            LUMS.append((float(np.cos(ang) * rr), float(30 + np.sin(ang) * rr * 0.45 + 30), w, t0 + 6 + k * 5,
                         COUL[k % len(COUL)], 11.0 if w else 6.0))
        D.fx_set(lum, lums=list(LUMS))
        kit.plan_large(D, 0.0, z=2.7, pieds=0.66, duree=150, pousse=1.08)
        kit.sfx(D, 'puissance/teleportation/magie_resonance_02', 0.5)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_07', 0.4, f=D.f + 40)
        yield 130
        # ================================================================ #37 : Evan observe toutes ces lumières sans comprendre
        EV.pose(nom(EV, 'regarde_en_haut', 'neutre'))
        kit._coupe(D, 'moyen', 'il observe', EV.x, EV.y + 30, 5.0, 30.0, 80, True, 1.04)
        D.cam.to(80, 'io', roll=-1.5)
        yield 36
        EV.face = -1
        yield 36
        # ================================================================ #38 : l'obscurité disparaît progressivement
        mus_cles += [(D.f, -8.0)]
        kit.plan_large(D, 0.0, z=2.6, pieds=0.70, duree=110, pousse=1.06)
        EV.face = 1
        D.bg = dict(D.bg)
        clair = decor2.variante('memoire', 'espace', 'normal')
        kit.sfx(D, 'puissance/vent/souffle_continu_01', 0.3, dur=4.0, fi=1.0, fo=1.0)
        for k in range(1, 81):
            D.bg['mix'] = (clair, k / 80.0)
            yield 1
        D.fx('flash', 20, 'screen', color=BLANC, alpha=0.6, curve='in')
        yield 20
        F.fin()
        D.mark('fin')
        mus_cles += [(D.f, -8.0)]
        fin = D.f
        kit.musique(D, MUS, debut_s=-f28 / FPS, db=-3.0, fondu_in=0.0, fondu_out=0.0, cles=mus_cles)
        print(f'  [calage] #28 (noir, début musique) : image {f28} ; fin : image {fin} -> s32 reprend la musique à '
              f'{(fin - f28) / FPS:.2f} s')
        yield D.N

    D.run(main())
    return D


def build_juste():
    D = build(170.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build(fin / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's31', workers=2, fondu=(8, 0))
