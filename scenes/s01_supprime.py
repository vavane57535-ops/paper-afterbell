"""SCÈNE 1 « Supprimé » (prologue, fiche : 70 s ; ici ~58 s, plus nerveux) — le cyberespace (D1).

Un petit serveur inconnu, « Les Potes du Lycée », meurt sous nos yeux : ses membres (PNJ en papier découpé) partent en pixels
sous les rayons rouges de Metallix (silhouette de dos, yeux rouges, jamais vu en entier), le proprio tape « /ban Metallix »
-> ERREUR : UTILISATEUR INTROUVABLE, l'île se replie comme une feuille et part en pixels, « Le serveur … a été supprimé. »,
compteur SERVEURS SUPPRIMÉS 3 411 -> 3 412, envoi en masse du faux nitro (4 000 messages), le viseur file d'île en île et se
bloque sur l'école d'Evan (fiche rouge : 1 024 MEMBRES — PROPRIÉTAIRE : EVAN — CE SOIR : ANNIVERSAIRE), « Ce soir, ils seront
tous connectés. », titre LE GRAND RAID qui glitche puis claque, neige de télé.

Effets et interface propres à la scène : engine/s01_supprime.py. Décor : engine/decor_cyber.py (+ la cour en plongée de
engine/decor_ecole.py, vue par le scanner de Metallix).

  python3 -I scenes/s01_supprime.py          -> out/film/s01.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s01_supprime.py build    construction + timeline + crédits seulement
  python3 -I scenes/s01_supprime.py png [f …] images de contrôle + planche-contact
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, decor_cyber as dc, decor_ecole as de
from engine import s01_supprime as s1
from engine.camera import Cam
from engine.director import FPS
from engine.gfx import W, H

NOM = 's01'
N = 1723
MUS = 'assets/music/libres/01_ouverture_cyber/cyberpunk_moonlight_sonata.mp3'
# étalonnage du cyberespace (calibré par work/s01/calib2.py : bleu nuit riche, pas violet saturé)
GR_CY = dict(sat=1.12, con=1.22, mul=(0.92, 0.86, 0.84), curve=0.35, pivot=0.45, shadows=(12, 2, -2), highlights=(2, 4, 8))
GR_POST = dict(sat=1.0, mul=(1.1, 1.1, 1.1), curve=0.35, pivot=0.5)
SIL = (34, 18, 16)                       # silhouette de Metallix (BGR) : on ne le voit jamais en entier ni en couleurs
SA = (W * 0.10, -60.0)                   # d'où partent les rayons dans la vue « île » : en haut à gauche, hors champ (Metallix)
ANG = -32.0                              # sens des rayons (degrés, y vers le haut) : vers la droite et le bas
# PNJ : (pseudo, x, d, couleur, forme, rôle) — pseudos inventés (aucun nom du serveur d'Evan)
PNJS = [('Lou', -150, 10, '#9ab0d8', 0, None), ('Sora', -95, 40, '#e8a4bc', 1, None), ('Max', -30, 0, '#84d4bc', 2, 'proprietaire'),
        ('Tibo', 35, 60, '#e6d27a', 0, None), ('Nao', 90, 20, '#f0b48c', 1, 'staff'), ('Kenzo', 150, -10, '#b4a4e4', 2, None),
        ('Pipou', -290, 125, '#a4d8e8', 1, None), ('Zed', 300, 115, '#d8b4e4', 0, None)]
MEMBRES0 = 37


def build():
    D, S = kit.scene(images=N, vue=dc.bg('large', 'nuit', dof=1.5), lumiere='nuit')
    cam = D.cam
    tl = D.kit['tl']
    kit.musique(D, MUS, debut_s=1.25, db=0.0, fondu_in=0.05, fondu_out=0.05,
                cles=[(0, -60), (96, -60), (104, 0)])          # muette sous l'avertissement (coupée sur le titre : voir L.)

    M = S.add('metallix', x=0, face=1)
    M.visible = False; M.sil = SIL; M.shadow = False
    S.rim(M, '#cfe6ff', amt=0.9, light=(0.0, 1.0))
    PN = {}

    # ------------------------------------------------------------------ outils
    def go(gen, cat='act'):
        return kit.maintenant(D, gen, cat)

    def freeze(n):
        """arrêt sur image : persos et tâches 'act' (les PNJ) gelés ; caméra, effets, interface continuent"""
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def snd(nom, vol=1.0, f=None, **kw):
        return kit.sfx(D, nom, vol, f=f, **kw)

    def decor(bg):
        D.bg = bg
        D.bg['grade'] = dict(GR_CY); D.post['grade'] = dict(GR_POST); D.post['vignette'] = 0.55

    def coupe(label, cx, cy, z, hc, roll=0.0, plan='action', pousse=None, n=60, e='lin'):
        for ef in D.fxs:                          # les effets posés dans le plan précédent s'arrêtent (sauf les PNJ)
            if ef.get('keep'): continue
            if ef['t0'] <= D.f and D.f - ef['t0'] < ef['dur']: ef['dur'] = max(0, D.f - ef['t0'])
        cam.free(); cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=False)
        cam.jx = cam.jy = 0.0
        if pousse: cam.to(n, e, zmul=pousse)
        D.kit['plan'] = plan
        tl['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=plan, label=label, z=round(z, 2)))

    def ile(on):
        for P in PN.values():
            if P.on: P.alpha = 1.0 if on else 0.0

    def cy_large(z, hc, frac):
        """cy de la vue 'large' qui pose le dessus de l'île des PNJ (y 0, d 900) à la hauteur `frac` de l'image"""
        Dz = 300.0 * (5.0 / z) ** 0.5
        s = z * Dz / (Dz + 900.0)
        return hc + ((frac - 0.5) * H - hc * s) / z

    def met(pose, x, top, sc, face=1, d=0.0):
        """Metallix en silhouette, agrandi (sc), le haut de la tête à `top` (fraction de la hauteur d'image) au cadrage courant"""
        M.visible = True; M.pose(pose); M.face = face; M.d = d
        M.sx = M.sy = sc; M.persp = True; M.sil = SIL; M.shadow = False
        M.x = x
        c = Cam(cam.cx, cam.cy, cam.z, 0.0, cam.hc_base)
        y0 = c.w2s(0, 0)[1]; y1 = c.w2s(0, 100)[1]; k = (y1 - y0) / 100.0
        M.y = (top * H - y0) / k - 36.0 * sc
        return M

    def handheld(n, amp=4.0, seed=3):
        r = np.random.default_rng(seed); ph = r.random(4) * 6.28

        def g():
            for i in range(n):
                t = i / FPS
                cam.jx = amp * (0.65 * math.sin(2 * math.pi * 2.2 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 3.1 * t + ph[1]))
                cam.jy = amp * 0.6 * (0.6 * math.sin(2 * math.pi * 1.9 * t + ph[2]) + 0.4 * math.sin(2 * math.pi * 2.9 * t + ph[3]))
                yield 1
            cam.jx = cam.jy = 0.0
        return go(g(), 'fx')

    def bulle(P, texte, n=40, size=40, delay=0, col='#2b2d31', snd_=True):
        D.fx('s01_bulle', n, 'over', delay=delay, x=P.x, y=P.h + 22, dd=P.d, texte=texte, size=size, col=col)
        if snd_: snd('tech/notifications/pop_instrument_01', 0.55, f=D.f + delay, pan=0.0)

    def sautille(P, n=2, h=7.0, per=9):
        def g():
            for i in range(n * per):
                P.saut = h * abs(math.sin(math.pi * i / per)); yield 1
            P.saut = 0.0
        go(g())

    def court(P, dx, n, face=None):
        def g():
            P.bras = 'cours'
            if face: P.face = face
            x0 = P.x
            for i in range(1, n + 1):
                if not P.on or P.dis > 0: return
                P.x = x0 + dx * i / n; P.saut = 3.0 * abs(math.sin(i * 0.9)); yield 1
            P.saut = 0.0
        go(g())

    # -------- rayons et coups (recettes de poids, analysis/ref_combat.md §2.3, adaptées aux PNJ de papier)
    PO = {1: dict(hs=2, sh=15, r=6.5, rec=0.35, n=6, w=20, streaks=4),
          2: dict(hs=4, sh=30, r=9.0, rec=0.9, n=7, w=26, streaks=6),
          3: dict(hs=7, sh=60, r=12.0, rec=1.5, n=10, w=40, streaks=8)}

    def rayon(b, w=24, n=8, src=SA, grow=2, glow_=1.0):
        return D.fx('s01_rayon', n, 'over', sa=src, b=b, w=w, grow=grow, fade=4, glow=glow_)

    def expulse(P, poids=2, dy=0.6, rot=-38.0, dis_n=16, note=''):
        """contact : le rayon touche le PNJ À CETTE IMAGE. Flash blanc 1 image, arrêt sur image, secousse, étoile + traits dans le
        sens du rayon, onde au sol, projection (pose « projeté » : penché en arrière, étiré) vers la droite qui décélère, et
        dissolution en pixels qui s'envolent dans le sens de la projection."""
        c = PO[poids]
        hx, hy = P.x, P.h * 0.45
        D.fx('hit', 5 + poids, 'over', x=hx, y=hy, d=P.d, r=c['r'], scheme='red', ang=ANG, n=11, streaks=c['streaks'])
        D.fx('sparks', 8 + 2 * poids, 'over', x=hx, y=hy, d=P.d, n=5 + 4 * poids, speed=0.9 + 0.4 * poids, scheme='red', ang=ANG + 10, spread=50, g=0.05)
        D.fx('s01_onde', 10 + 3 * poids, 'under', x=P.x, d=P.d, r0=6.0, r1=26.0 + 22 * poids, flat=0.45, w=8 + 4 * poids)
        if poids >= 2: D.fx('puff', 12, 'under', x=P.x, y=0.0, d=P.d, kind='dust_m', scale=0.55, vx=0.8)
        freeze(c['hs']); cam.shake(c['sh'], 4 + poids * 2)
        if poids >= 2: cam.punch(0.03 * poids)
        kit.impact(D, 'metallix', P.nom, puissance=poids + 1, note=note or f'rayon -> {P.nom}')

        def g():
            x0, s0 = P.x, P.saut
            P.teinte = 'w'; P.bras = 'leves'
            yield 1
            P.teinte = 'r'
            n = int(4 + 4 * poids)
            tot = int(dis_n * 1.4) + 2
            for i in range(1, tot + 1):
                u = min(1.0, i / n); e = 1 - (1 - u) ** 3
                P.x = x0 + c['rec'] * P.h * e
                P.saut = s0 + dy * P.h * math.sin(math.pi * u) * (1.0 if poids >= 2 else 0.4)
                P.rot = rot * e
                P.sx = 1.0 + 0.30 * (1 - u)
                P.dis = i / dis_n
                yield 1
            P.alpha = 0.0; P.on = False
        go(g())

    def notif(t, titre, texte, tcol, acol, lettre, lis='#ff2a1a'):
        PILE['p']['items'].append((t - PILE['t0'], titre, texte, tcol, acol, lettre, lis))

    def membres(n):
        S.members_set(MEMB, n)

    PILE = None
    MEMB = None

    # ------------------------------------------------------------------ le film
    def main():
        nonlocal PILE, MEMB
        for (nm, x, d, col, forme, role) in PNJS:
            dd = (0.0, -1.0) if role == 'proprietaire' else (0.9, -0.45)
            P = s1.Pnj(D, nm, x, d=d, col=col, forme=forme, h=40.0, role=role, dur=N, dis_dir=dd)
            P.h = 40.0; P.on = True; P.alpha = 0.0
            PN[nm] = P
        P_ = PN
        decor(dc.bg('large', 'nuit', dof=1.5))

        # A. carton d'avertissement (3,5 s)
        D.ui('s01_avert', 105)
        snd('tech/bips/bip_appareil_01', 0.5, f=2)
        snd('tech/glitch/champ_electromagnetique_01', 0.35, dur=3.4, fi=0.8, fo=0.4)
        cam.cut(cx=0, cy=100, z=1.6, hc=260, auto_hc=False)
        yield 105

        # B. le cyberespace : la caméra fonce vers une petite île-serveur (2,8 s)
        coupe('cyberespace : on fonce vers l\'île', 0, cy_large(1.45, 260, 0.36), 1.45, 260, plan='large')
        cam.to(90, 'in3', z=4.6, cy=cy_large(4.6, 200, 0.52), hc_base=200)
        dc.flux(D, 90, densite=1.4, vitesse=1.3)
        snd('puissance/grondements/passage_puissant_01', 0.55, start=2.6, dur=3.0, fi=0.3, fo=0.5)
        snd('combat/whoosh/whoosh_lourd_05', 0.7, f=D.f + 76)
        snd('tech/glitch/champ_electromagnetique_02', 0.22, dur=16.0, fi=1.0, fo=1.0)        # bourdonnement des données
        yield 90

        # C1. la vie du serveur : plan large de l'île (2,5 s)
        decor(dc.bg('ile', 'nuit'))
        coupe('Les Potes du Lycée', 0, 36, 3.3, 40, plan='large', pousse=1.05, n=87)
        ile(True)
        MEMB = D.ui('members', None, n=MEMBRES0)
        PILE = D.ui('s01_pile', None, items=[], max=4, compteur=True, scale=0.92)
        dc.flux(D, 87, densite=0.8)
        sautille(P_['Sora'], 3, 8.0); sautille(P_['Tibo'], 3, 8.0, per=8)
        bulle(P_['Lou'], 'gg ce soir !!', 34, size=40, delay=4)
        bulle(P_['Kenzo'], 'qui vient en voc ?', 44, size=40, delay=34)
        snd('ambiance/rires/gloussements_groupe_01', 0.35, f=D.f + 2, dur=2.6, fo=0.6)
        yield 87

        # C2. le proprio (couronne) et sa staff : gros plan chaleureux (1,6 s)
        coupe('le proprio', -2, 30, 6.2, 30, plan='gros', pousse=1.04, n=48)
        P_['Max'].face = 1; P_['Nao'].face = -1
        sautille(P_['Max'], 1, 5.0, per=10)
        bulle(P_['Max'], 'vous êtes les meilleurs', 40, size=44, delay=3)
        yield 48

        # D. Metallix, de dos, face à l'île (1,9 s)
        ile(False)
        decor(dc.bg('large', 'nuit', dof=1.5))
        coupe('Metallix de dos', -20, cy_large(5.0, 220, 0.40) + 30, 5.0, 220, plan='gros', pousse=1.06, n=57)
        met('dos_vol', -80, 0.36, 6.2)
        snd('tech/propulseurs/turbine_continu_01', 0.3, dur=1.9, fi=0.3, fo=0.4)
        snd('ambiance/coeur/battement_coeur_unique_01', 0.8, f=D.f + 4)
        yield 30
        M.pose('dos_elan_bras_tendu'); M.face = -1                    # il désigne l'île (bras vers la droite, œil rouge)
        snd('tech/servos/servo_gros2_45deg', 0.7)
        D.fx('s01_oeil', 27, 'over', x=M.x - 2.0 * M.sx, y=M.y + 30.5 * M.sy, r=1.3, streak=0.4, allume=3)
        snd('ambiance/coeur/battement_coeur_unique_02', 0.8, f=D.f + 6)
        yield 27

        # E. les yeux qui s'allument (0,7 s)
        decor(dc.bg('ile', 'profond', sans_ile=True))
        coupe('yeux rouges', 0, 21.3, 40.0, 30, plan='gros', pousse=1.06, n=22, e='out3')   # buste : jamais en entier
        met('face_tete_basse', 0, 0.0, 1.0); M.sy = M.sx = 1.0; M.y = 0.0; M.face = 1
        M.eyes = dict(amt=0.0, color='#ff2a1a', r=1.6, streak=0.0)
        S.eyes(M, 1.0, dur=4, streak=0.7)
        snd('puissance/electricite/decharge_tesla_01', 0.8)
        snd('puissance/teleportation/apparition_claque_01', 0.7, f=D.f + 3)
        D.chroma(6, 4)
        yield 22
        M.visible = False

        # F1. le scanner balaie l'île (0,9 s)
        decor(dc.bg('ile', 'nuit'))
        coupe('scan de l\'île', 0, 36, 3.3, 40, plan='large', pousse=1.03, n=27)
        ile(True)
        D.fx('s01_balayage', 22, 'over', sens=1, larg=200, alpha=0.6)
        snd('tech/scan/scanner_rapide_01', 0.7, dur=1.0, fo=0.3)
        for nm in ('Lou', 'Sora', 'Kenzo', 'Tibo'):
            P_[nm].bras = 'leves'
        bulle(P_['Tibo'], '?!', 24, size=46, delay=8)
        yield 27

        # F2. premier rayon : Sora (coup moyen) (1,2 s)
        coupe('premier rayon', -100, 31, 5.4, 30, plan='action', pousse=1.05, n=36)
        handheld(36, 4)
        P = P_['Sora']
        yield 4                                                           # anticipation : le rayon arrive (2 images)
        rayon((P.x, 18.0, P.d), w=28, n=10)
        snd('tech/lasers/blaster_ressort_05', 1.0, f=D.f + 2, coup=2)
        snd('tech/lasers/soudure_arc_01', 0.7, f=D.f + 2)
        yield 2
        expulse(P, 2)
        snd('puissance/debris/eclats_ceramique_01', 0.6, f=D.f + 3)
        notif(D.f + 4, 'Sora', 'a été expulsé du serveur', '#dbdee1', '#e8a4bc', 'S')
        snd('tech/notifications/pop_instrument_01', 0.6, f=D.f + 4)
        membres(MEMBRES0 - 1)
        P_['Lou'].bras = 'leves'; P_['Lou'].face = 1
        yield 30

        # F3. panique (0,9 s)
        coupe('panique', -60, 30, 6.0, 30, plan='action', pousse=1.04, n=28)
        bulle(P_['Max'], "C'EST QUOI ÇA ???", 26, size=44, delay=2)
        court(P_['Lou'], -70, 40, face=-1)
        P_['Max'].bras = 'leves'
        snd('ambiance/coeur/battement_coeur_unique_01', 0.6, f=D.f + 6)
        yield 28

        # F4. rafale : trois rayons en 1 s, caméra à l'épaule qui suit (1,8 s)
        coupe('rafale', -40, 50, 3.0, 40, plan='action')
        handheld(54, 6, seed=5)
        court(P_['Kenzo'], 60, 40, face=1); court(P_['Pipou'], -40, 40, face=-1)
        P_['Tibo'].bras = 'cours'
        for k_, (nm, poids) in enumerate((('Lou', 1), ('Kenzo', 2), ('Pipou', 1))):
            P = P_[nm]
            cam.to(6, 'out3', cx=P.x * 0.6)
            yield 3
            rayon((P.x, 18.0, P.d), w=PO[poids]['w'], n=8)
            snd(f'tech/lasers/blaster_ressort_0{2 + 3 * k_}', 0.95, f=D.f + 2, coup=poids + 1)
            yield 2
            expulse(P, poids, note='rafale')
            snd(f'puissance/debris/eclats_ceramique_0{k_ + 1}', 0.45, f=D.f + 2)
            notif(D.f + 3, nm, 'a été expulsé du serveur', '#dbdee1', P.e['p']['col'], nm[0])
            snd('tech/notifications/pop_instrument_01', 0.45, f=D.f + 3)
            membres(MEMBRES0 - 2 - k_)
            yield 4 + PO[poids]['hs']
        yield 12

        # F4b. Metallix, de dos, le bras tendu : le rayon part de sa main (1,0 s)
        ile(False)
        decor(dc.bg('large', 'nuit', dof=1.5))
        coupe('Metallix tire', -20, cy_large(5.0, 220, 0.40) + 30, 5.0, 220, plan='gros', pousse=1.05, n=30)
        met('dos_elan_bras_tendu', -110, 0.38, 5.8, face=-1)
        # le poing (point le plus haut à droite de la silhouette, mesuré : work/s01/met_main.py) = départ des rayons
        hx, hy = Cam(cam.cx, cam.cy, cam.z, 0.0, cam.hc_base).w2s(M.x + 16.0 * M.sx, M.y + 33.8 * M.sy)
        for k_ in range(3):
            D.fx('s01_rayon', 7, 'over', delay=2 + 9 * k_, sa=(hx, hy), b=(W * (0.60 + 0.07 * k_ - 0.10 * (k_ == 2)), H * (0.55 + 0.02 * k_)), w=22, grow=2, fade=3)
            snd(f'tech/lasers/blaster_ressort_0{7 + k_}', 0.8, f=D.f + 3 + 9 * k_)
        D.fx('s01_oeil', 30, 'over', x=M.x - 2.0 * M.sx, y=M.y + 30.5 * M.sy, r=1.3, streak=0.5, allume=1)
        yield 30

        # F5. Tibo court vers l'école : touché dans le dos (coup léger) (1,0 s)
        decor(dc.bg('ile', 'nuit'))
        coupe('Tibo fuit', 20, 30, 6.0, 30, plan='action')
        ile(True); M.visible = False
        P = P_['Tibo']
        court(P, 22, 10, face=1)
        cam.to(12, 'lin', cx=40)
        yield 6
        rayon((P.x + 7, 18.0, P.d), w=22, n=8)
        snd('tech/lasers/blaster_ressort_11', 0.95, f=D.f + 2, coup=2)
        yield 2
        expulse(P, 1, note='dans le dos')
        notif(D.f + 3, 'Tibo', 'a été expulsé du serveur', '#dbdee1', '#e6d27a', 'T')
        snd('tech/notifications/pop_instrument_01', 0.45, f=D.f + 3)
        membres(MEMBRES0 - 5)
        yield 22

        # F6. Nao (staff) se jette devant le proprio : coup LOURD, projetée hors de l'île (2,3 s)
        coupe('Nao protège Max', 20, 31, 5.0, 30, plan='action')
        Pn, Pm = P_['Nao'], P_['Max']
        Pm.bras = 'leves'; Pm.face = 1
        Pn.face = -1

        def saute_devant():
            x0, d0 = Pn.x, Pn.d
            for i in range(1, 9):
                u = i / 8; k = gfx_ease(u)
                Pn.x = x0 + (Pm.x + 22 - x0) * k; Pn.d = d0 * (1 - k); Pn.saut = 16 * 4 * u * (1 - u); yield 1
            Pn.saut = 0.0; Pn.bras = 'leves'
        go(saute_devant())
        snd('combat/whoosh/whoosh_moyen_04', 0.7, f=D.f + 2)
        yield 8
        bulle(Pn, 'PAS LUI !', 28, size=46)
        D.fx('s01_viseur', 14, 'over', stops=[(0, Pn.x, 20.0, Pn.d, '')], lock=0, lock_label='CIBLE : NAO', R=60.0, label_pos='bas')
        snd('tech/servos/servo_gros2_90deg', 0.6)
        snd('tech/bips/bip_detecteur_co_01', 0.45, f=D.f + 2)
        cam.to(10, 'in3', z=7.4, cx=Pn.x - 6, cy=27)                    # la caméra pousse (anticipation 10 images)
        yield 10
        rayon((Pn.x, 18.0, Pn.d), w=46, n=12, glow_=1.4)
        snd('combat/whoosh/whoosh_lourd_03', 0.8, f=D.f + 1)
        yield 2
        D.fx('flash', 1, 'top', color=(255, 255, 255), alpha=1.0, curve='hold', delay=1)       # 1 image blanche
        D.fx('orb', 6, 'under', delay=1, x=Pn.x + 10, y=20.0, d=Pn.d, r=34.0, scheme='fire', alpha=0.55)        # halo orange derrière
        expulse(Pn, 3, dy=1.4, rot=-75.0, dis_n=26, note='coup lourd : Nao')
        D.fx('lines_r', 7, 'screen', delay=2, x=Pn.x, y=18.0, d=Pn.d, n=48, inner=0.30, alpha=0.6, fadeout=4)
        D.fx('ring', 12, 'under', x=Pn.x, y=18.0, d=Pn.d, r0=4, r1=60, flat=1.0, width=3.0, alpha=0.8, color=(60, 130, 255))
        snd('combat/coups/coup_poing_tres_lourd_01', 1.0, coup=4)
        snd('puissance/electricite/court_circuit_07', 0.8)
        snd('puissance/debris/eclats_ceramique_03', 0.7, f=D.f + 4)
        D.chroma(8, 6)
        yield PO[3]['hs']
        cam.to(26, 'out3', cx=Pn.x + 95, z=4.6, cy=40)                 # la caméra suit la projection (panoramique filé)
        notif(D.f + 2, 'Nao', 'a été expulsée du serveur', '#3aa0ff', '#f0b48c', 'N')
        snd('tech/notifications/pop_instrument_01', 0.5, f=D.f + 2)
        membres(MEMBRES0 - 6)
        yield 34

        # F7. pluie de rayons sur l'île : tous les autres membres partent (2,0 s)
        coupe('pluie de rayons', 0, 60, 2.1, 46, plan='large', pousse=0.96, n=66, e='out3')
        handheld(66, 7, seed=9)
        rr = np.random.default_rng(11)
        for k_ in range(14):
            dl = 2 + int(k_ * 3.6)
            bx = float(rr.uniform(-280, 280)); bd = float(rr.uniform(70, 170))
            D.fx('s01_rayon', 6, 'over', delay=dl, sa=(W * float(rr.uniform(0.0, 0.35)), -60.0), b=(bx, 10.0, bd), w=14, grow=2, fade=3)
            D.fx('s01_onde', 10, 'under', delay=dl + 2, x=bx, d=bd, r0=4.0, r1=34.0, flat=0.45, w=8)
            D.fx('sparks', 8, 'over', delay=dl + 2, x=bx, y=12.0, d=bd, n=10, speed=1.0, scheme='red', ang=70, spread=70, g=0.05)
            if k_ % 2 == 0: snd(f'tech/lasers/blaster_ressort_{1 + k_ % 12:02d}', 0.55, f=D.f + dl + 2, coup=2)
        P = P_['Zed']
        rayon((P.x, 18.0, P.d), w=18, n=7)
        def zed():
            yield 2
            expulse(P, 1, note='pluie : Zed')
        go(zed())
        noms = ['Zed', 'Ilyes', 'Jade', 'Momo', 'Yuki', 'Rayan', 'Léa', 'Paco', 'Nina', 'Gus', 'Elio', 'Tess', 'Kaï', 'Ana',
                'Sam', 'Lila', 'Noé', 'Bibi', 'Ugo', 'Mya', 'Teo', 'Zoé', 'Ali', 'Cléo', 'Hugo', 'Iris', 'Vic', 'Lino', 'Rosa']
        cols = ['#d8b4e4', '#9ad0a4', '#f0a4a4', '#a4b8f0', '#f0d0a4']
        for k_, nm in enumerate(noms):
            notif(D.f + 3 + int(k_ * 1.6), nm, 'a été expulsé du serveur', '#dbdee1', cols[k_ % 5], nm[0])
        def compte():
            n = MEMBRES0 - 6
            for k_ in range(len(noms)):
                yield 2 if k_ % 3 else 1
                n -= 1; membres(max(1, n))
        go(compte(), 'fx')
        snd('tech/notifications/carillon_instrument_01', 0.5, f=D.f + 4)
        snd('puissance/debris/retombee_debris_01', 0.5, f=D.f + 10)
        yield 66
        membres(1)

        # F8. seul, le proprio tape /ban Metallix -> ERREUR (2,3 s)
        coupe('/ban', -30, 30, 6.4, 30, plan='gros', pousse=1.05, n=70)
        Pm.bras = 'tape'; Pm.face = 1
        PILE['dur'] = D.f - PILE['t0'] + 1
        SA_ = D.ui('s01_saisie', 70, salon='#général', texte='/ban Metallix', t_tape=6, cps=0.85, t_entree=26, t_err=29,
                   err='ERREUR : UTILISATEUR INTROUVABLE')
        snd('tech/clavier/clavier_mecanique_01', 0.8, f=D.f + 6)
        snd('tech/clavier/clavier_mecanique_01', 0.7, f=D.f + 16, rate=1.1)
        snd('tech/clavier/clic_bouton_01', 0.9, f=D.f + 26)
        yield 29
        snd('tech/bips/acces_refuse_buzzer_01', 1.0)
        snd('tech/bips/erreur_instrument_01', 0.8)
        D.glitch(2, 0.7); cam.shake(12, 4)
        Pm.bras = 'leves'; Pm.teinte = None
        sautille(Pm, 1, 4.0, per=6)
        yield 41

        # F9. il lève les yeux : Metallix au-dessus de lui, yeux rouges (1,2 s)
        ile(False)
        decor(dc.bg('large', 'profond', sans_ile=True, dof=1.5))
        coupe('Metallix au-dessus', 0, 40, 4.0, 60, plan='gros', pousse=1.07, n=36, e='out3')
        met('face_vol_bras_ecartes_tete_basse', 0, 0.10, 6.6)
        M.eyes = dict(amt=1.0, color='#ff2a1a', r=1.6, streak=0.5)
        snd('tech/lasers/bourdonnement_transfo_ht_01', 0.6, dur=1.3, fi=0.1, fo=0.3)
        snd('ambiance/coeur/battement_coeur_unique_01', 0.9, f=D.f + 2)
        yield 36
        M.visible = False; M.eyes = None

        # F10. le rayon final sur l'île (charge 22 images, 2 images blanches, secousse ±150, dézoom) (2,0 s)
        decor(dc.bg('ile', 'nuit'))
        coupe('rayon final', -30, 52, 2.6, 40, plan='large')
        ile(True)
        Pm.bras = 'leves'; Pm.face = 1
        D.fx('flash', 22, 'screen', color=(20, 10, 120), alpha=0.45, curve='in')                 # le fond s'assombrit, rouge
        D.fx('lines_r', 22, 'screen', sx=SA[0] + 80, sy=40, n=40, inner=0.15, alpha=0.5, color=(60, 60, 255), fadein=8)
        D.fx('flare', 22, 'over', sx=SA[0] + 60, sy=30, size=2.2, scheme='red', halo=1.2)
        snd('puissance/charge/montee_puissance_02', 0.9, dur=0.8, fo=0.1)
        snd('tech/lasers/grand_ressort_tension_01', 0.6)
        yield 22
        rayon((Pm.x, 8.0, Pm.d), w=110, n=24, grow=2, glow_=1.8)
        yield 2
        D.fx('flash', 2, 'top', color=(255, 255, 255), alpha=1.0, curve='hold')                # 2 images blanches
        freeze(9); cam.shake(160, 14); cam.to(14, 'out3', zmul=0.70)                            # dézoom ~3 %/image
        D.fx('s01_onde', 26, 'under', x=Pm.x, d=Pm.d, r0=10.0, r1=520.0, flat=0.45, w=40)
        D.fx('hit', 10, 'over', x=Pm.x, y=12.0, d=Pm.d, r=18.0, scheme='red', ang=-60, n=13, streaks=12)
        D.fx('lines_r', 8, 'screen', delay=2, x=Pm.x, y=12.0, n=64, inner=0.25, alpha=0.8, fadeout=5)
        D.fx('debris', 30, 'over', x=Pm.x, y=0.0, n=26, speed=3.4, ang=90, spread=140, g=0.12, pal='rock')
        kit.impact(D, 'metallix', 'Les Potes du Lycée', puissance=4, note='rayon final : le serveur est supprimé')
        snd('puissance/explosions/explosion_enorme_02', 1.0, coup=4)
        snd('combat/metal/metal_tres_lourd_01', 0.7)
        snd('puissance/electricite/court_circuit_08', 0.6, f=D.f + 4)
        for P in P_.values():                                            # le proprio ne s'expulse pas : il part AVEC le serveur
            if P.on and P.nom != 'Max': P.alpha = 0.0; P.on = False

        def max_part():
            yield 9
            Pm.teinte = 'w'
            for i in range(1, 22):
                Pm.dis = i / 15.0; Pm.saut = i * 0.6; yield 1
            Pm.alpha = 0.0; Pm.on = False
        go(max_part())
        yield 30

        # F11. l'île se replie comme une feuille et part en pixels ; la barre des serveurs perd son icône (5,0 s)
        cam.to(20, 'io', cx=0.0)                                         # même plan que le rayon final : l'île se recentre
        cam.to(150, 'io', zmul=0.82)                                     # et la caméra s'approche pendant le pliage
        dc.repli(D, 140, pli=0.55)
        dc.flux(D, 150, densite=0.6)
        LI = D.ui('s01_liste', 150, icones=[('MC', '#5865f2'), ('JV', '#eb459e'), ('LP', '#84d4bc'), ('AR', '#f0b232'), ('FR', '#3ba55d'), ('Wi', '#9b59b6')],
                  cible=2, t_suppr=104, nom='Les Potes du Lycée')
        snd('ambiance/papier/page_tournee_03', 1.0, f=D.f + 22)
        snd('ambiance/papier/livre_ferme_01', 0.9, f=D.f + 40)
        snd('ambiance/papier/page_tournee_01', 1.0, f=D.f + 50)
        snd('ambiance/papier/livre_ferme_01', 1.0, f=D.f + 74)
        snd('ambiance/papier/papier_froisse_01', 0.8, f=D.f + 78)
        snd('puissance/teleportation/magie_scintille_07', 0.6, f=D.f + 80, dur=3.0, fo=0.8)
        snd('puissance/debris/retombee_debris_02', 0.5, f=D.f + 84)
        snd('puissance/explosions/explosion_lointaine_01', 0.6, f=D.f + 80)
        snd('combat/whoosh/whoosh_lourd_01', 0.6, f=D.f + 20)
        snd('tech/bips/erreur_buzz_jeu_01', 0.7, f=D.f + 104)
        PILE2 = D.ui('s01_pile', 150 - 108, delay=108, items=[(0, 'Les Potes du Lycée', 'Le serveur a été supprimé.', '#ff6a5a', '#84d4bc', 'LP', '#ff2a1a')],
                     max=1, compteur=False, scale=1.05)
        snd('tech/notifications/ding_instrument_grave_01', 0.8, f=D.f + 108)
        MEMB['dur'] = D.f - MEMB['t0'] + 1
        yield 150

        # G. compteur de Metallix : 3 411 -> 3 412 ; « Suivant. » (2,6 s)
        coupe('compteur', -20, cy_large(4.0, 220, 0.40) + 24, 4.0, 220, plan='gros', pousse=1.04, n=78)
        decor(dc.bg('large', 'nuit', sans_ile=True, dof=1.5))
        met('dos_vol', 105, 0.28, 7.0)
        D.ui('s01_compteur', 50, n0=3411, n1=3412, t_change=14, px=0.30, pw=0.50)
        snd('tech/servos/cle_a_choc_01', 0.6, f=D.f + 10)
        snd('combat/metal/metal_clank_03', 1.0, f=D.f + 14)
        snd('tech/machines/gros_interrupteur_industriel_01', 0.7, f=D.f + 14)
        yield 50

        # G2. gros plan : il tourne la tête par-dessus l'épaule — « Suivant. » (1,5 s)
        coupe('Suivant.', 60, cy_large(6.0, 220, 0.30) + 30, 6.0, 220, plan='gros', pousse=1.05, n=44)
        met('dos_vol_regarde_epaule', 90, 0.20, 6.7)
        D.fx('s01_oeil', 44, 'over', x=M.x - 2.5 * M.sx, y=M.y + 31.0 * M.sy, r=2.4, streak=1.0, allume=3)
        snd('tech/servos/servo_gros2_20deg', 0.6)
        yield kit.replique(D, 'metallix', 'Suivant.', acteur=None, voix='assets/sfx/voix/metallix/metallix_grave_01.wav', pos='bas', dur=40)
        M.visible = False

        # H. le faux nitro envoyé en masse : 4 000 messages (3,6 s)
        coupe('nitro en masse', 0, cy_large(1.7, 260, 0.30), 1.7, 260, plan='large', pousse=0.95, n=108)
        dc.flux(D, 108, densite=1.6, vitesse=1.5)
        D.ui('s01_ecrit', 20)
        snd('tech/clavier/clavier_rapide_01', 0.8, dur=0.9, fo=0.2)
        D.ui('s01_nitro', 88, delay=14, t_envoi=30, n_total=4000, dur_envoi=34, t_essaim=70)
        snd('tech/notifications/kalimba_deux_notes_01', 0.7, f=D.f + 16)
        snd('tech/clavier/souris_clic_01', 0.9, f=D.f + 44)
        for k_ in range(10):
            snd('tech/notifications/pop_instrument_01', 0.35 + 0.03 * k_, f=D.f + 46 + 4 * k_, rate=1.0 + 0.04 * k_)
        D.fx('s01_messages', 40, 'over', delay=84, src=(W / 2, H * 0.52), n=110, every=0.3, vol=14, zone=(0, H * 0.15, W, H * 0.95))
        snd('combat/whoosh/dash_ultra_rapide_01', 0.8, f=D.f + 85)
        snd('combat/whoosh/dash_ultra_rapide_04', 0.7, f=D.f + 92)
        snd('tech/notifications/carillon_instrument_01', 0.5, f=D.f + 90)
        yield 108

        # I. grand zoom arrière sur des milliers d'îles : le viseur file d'île en île et se bloque (5,3 s)
        coupe('viseur', 0, cy_large(2.6, 230, 0.45), 2.6, 230, plan='large')
        cam.to(177, 'io', z=1.30, cy=cy_large(1.30, 280, 0.42), hc_base=280)
        dc.flux(D, 177, densite=1.0)
        # îles choisies pour rester dans le cadre pendant tout le zoom arrière (positions écran vérifiées avec dc.Proj :
        # work/s01/viseur_calc2.py) ; la cible est l'île-école n° 24, le viseur la verrouille puis la caméra la recentre
        iles = dc.iles_place('large')
        cible = iles[24]
        lab = ['212 MEMBRES — IGNORÉ', '9 MEMBRES — IGNORÉ', '640 MEMBRES — IGNORÉ', '77 MEMBRES — IGNORÉ', '1 890 MEMBRES — IGNORÉ',
               '31 MEMBRES — IGNORÉ']
        T0, PAS = 8, 20
        stops = []
        for k_, n_ in enumerate((51, 45, 96, 91, 111, 106)):
            i = iles[n_]
            stops.append((T0 + PAS * k_, i[1], i[2] + 10.0, i[3], lab[k_]))
            snd('tech/bips/bip_montre_01', 0.7, f=D.f + T0 + PAS * k_ + 5)
            snd('tech/servos/servo_petit_20deg', 0.5, f=D.f + T0 + PAS * k_)
        t_lock = T0 + PAS * 6 + 13
        stops.append((t_lock - 12, cible[1], cible[2] + 10.0, cible[3], ''))
        D.fx('s01_viseur', 177, 'over', stops=stops, lock=t_lock, vue='large', R=62.0, lock_label='CIBLE VERROUILLÉE')
        snd('tech/servos/servo_gros2_90deg', 0.7, f=D.f + t_lock - 10)
        snd('combat/metal/metal_clank_01', 1.0, f=D.f + t_lock)
        snd('tech/machines/gros_interrupteur_industriel_01', 0.8, f=D.f + t_lock)
        snd('tech/alarmes/detecteur_fumee_01', 0.5, f=D.f + t_lock + 4)
        yield t_lock
        zf = 1.30 * 2.6; Dz = 300.0 * (5.0 / zf) ** 0.5; sf = zf * Dz / (Dz + cible[3])
        cam.to(177 - t_lock, 'in3', cx=cible[1], cy=280 + (0.47 * H - H / 2 - (280 - cible[2] - 10.0) * sf) / zf, zmul=2.6)
        cam.shake(20, 6)
        yield 177 - t_lock

        # J. le scanner plonge sur l'école en papier d'Evan : fiche rouge (3,4 s)
        decor(de.bg('cour', 'coucher'))
        D.bg['grade'] = dict(kit.GRADE_BG)
        coupe('scanner : l\'école d\'Evan', 700, 115, 1.9, 60, plan='large')
        cam.to(110, 'out3', zmul=1.18, cx=600)                          # la tour de l'horloge reste au tiers gauche
        D.zoomblur(0, 40, 0.10, 6)
        D.post['hud'] = dict(v=2, amt=1.0, tint=0.5, contrast=1.1, visor=True, wave=False, gauge=False, radar=False)
        D.fx('s01_viseur', 110, 'over', stops=[(0, 0.0, 500.0, 1340.0, '')], lock=0, lock_label='', R=70.0, vue=('ecole', 'cour'))
        D.ui('s01_fiche', 110, t0=4, cps=1.6, titre='CIBLE VERROUILLÉE', x=0.445,
             lignes=[('1 024 MEMBRES', '#ffd0c8'), ('PROPRIÉTAIRE : EVAN', '#ffffff'), ('CE SOIR : ANNIVERSAIRE', '#ff6a5a')])
        snd('tech/scan/scanner_rapide_01', 0.6, start=0.5, dur=1.6, fo=0.4)
        snd('tech/clavier/clavier_rapide_01', 0.6, f=D.f + 6, dur=2.0, fo=0.3)
        snd('combat/whoosh/dash_rapide_01', 0.7)
        snd('tech/bips/bip_touche_talkie_01', 0.7, f=D.f + 60)
        yield 110
        D.post.pop('hud', None)

        # K. gros plan des yeux : « Ce soir, ils seront tous connectés. » (2,6 s)
        decor(dc.bg('ile', 'profond', sans_ile=True))
        coupe('Ce soir', 0, 20.6, 36.0, 30, plan='gros', pousse=1.10, n=78, e='lin')
        met('face_tete_basse', 0, 0.0, 1.0); M.sy = M.sx = 1.0; M.y = 0.0; M.face = 1
        M.eyes = dict(amt=1.0, color='#ff2a1a', r=1.6, streak=0.4)
        snd('tech/lasers/bourdonnement_transfo_ht_01', 0.4, dur=2.6, fi=0.3, fo=0.4)
        n = kit.replique(D, 'metallix', 'Ce soir, ils seront tous connectés.', voix='assets/sfx/voix/metallix/metallix_voix_01.wav', pos='bas', delay=4)
        yield 4 + n + 6
        S.eyes(M, 1.0, dur=4, streak=1.2)
        snd('puissance/electricite/decharge_tesla_02', 0.6)
        yield 4
        M.visible = False; M.eyes = None

        # L. titre : LE GRAND RAID glitche, puis claque (coup sec, impact grave) ; neige de télé (3,6 s)
        decor(dc.bg('large', 'profond', sans_ile=True, dof=1.5))
        coupe('titre', 0, cy_large(1.6, 260, 0.40), 1.6, 260, plan='large', pousse=1.03, n=110)
        D.post['grade']['mul'] = (0.7, 0.7, 0.7)
        t_stab = D.f + 26
        D.ui('s01_titre', 108, t_stab=26)
        snd('tech/glitch/interference_gsm_01', 0.7, dur=0.9, fo=0.1)
        snd('puissance/explosions/explosion_enorme_03', 1.0, f=t_stab, coup=4)
        snd('combat/metal/metal_grave_01', 0.8, f=t_stab)
        D.kit['musique']['cles'] = [(0, -60), (96, -60), (104, 0), (t_stab - 1, 0), (t_stab + 1, -60)]   # coupée net sur le coup sec
        yield 26
        cam.shake(40, 8); D.fx('flash', 1, 'top', color=(255, 255, 255), alpha=0.8, curve='hold')
        yield 54
        D.ui('s01_neige', 28)
        snd('tech/radio/parasites_radio_01', 0.6, dur=1.0, fo=0.2)
        yield 28
        print('  fin de la scène à l\'image', D.f, f'({D.f / FPS:.2f} s)')
        yield D.N

    def gfx_ease(u):
        return 1 - (1 - u) ** 2

    D.run(main())
    return D


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 6), titre='Scène 1 — Supprimé')
