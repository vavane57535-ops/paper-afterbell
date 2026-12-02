"""SCÈNE 10 « Le plan » (12:25 -> 13:15 dans la structure, fiche story/structure.md §4 sc. 10) — espoir, humour léger, menace.

  python3 -I scenes/s10_le_plan.py            construit, mixe, rend out/film/s10.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s10_le_plan.py build      construction + timeline + crédits + mesures de rythme (rapide)
  python3 -I scenes/s10_le_plan.py png [f …]  images de contrôle (out/film/s10_controle/) + planche-contact

Déroulé (≈ 45 s, plus nerveux que la fiche : 50 s) :
  #bienvenue (lampe chaude, poussière) : Evan amer à la fenêtre (« Personne y touchera… Tu parles. ») -> il va s'excuser
  auprès de Sasaki (« Pardon. C'est pas toi le méchant. ») / « J'voulais juste vous offrir du nitro… » / Erzo : « On sait,
  gros. » -> Darky : « Sasaki a tout filmé. Regardez. » -> INSERT la vidéo de Sasaki (sc. 6, téléphone, cour au crépuscule) :
  rafale d'Evan sur Metallix (4 contacts, le noyau s'allume à CHAQUE coup ; le dernier, une homing attack, est un coup lourd :
  blanc 1 image, coupe ×1,8, arrêt, secousse ±60, halo, projection en glissade) ; ralenti x0,25 puis PAUSE ; le noyau entouré
  au feutre rouge (« Son noyau. ») ; plus loin dans la vidéo : le viseur rouge sur Evan SEUL, puis il saute sur Ashura
  (« une cible à la fois ») -> le plan : Ashura (« La tour est de l'autre côté de la cour. ») pendant qu'Hanane l'écrit au
  tableau avec l'éclair de son doigt ; Luna (« On emmène Sasaki en haut, il débranche l'appli. ») ; Darky (« Et j'ai ce qu'il
  faut au garage. » + la photo de la Darkymobile postée dans le salon) / « Pourquoi t'as un garage ? » / « POUR LES BEST-OF. »
  ; Sasaki (« Et moi j'ai bricolé des trucs ! ») : son marteau tourne… et sonne Erzo ; Evan : « On reste collés. Une cible à la
  fois, il a dit ? » / « Alors personne joue perso. » (la musique monte, Erzo entrechoque ses poings) -> NOTIFICATION
  « Metallix a désarchivé #bienvenue. » (la musique coupée net par un craquement, la lampe vacille) -> au tableau : « Metallix
  est en train d'écrire… » puis, en rouge par-dessus le plan : « J'ai lu le plan. Il est mignon. » -> la salle se plie comme
  une feuille de papier (les coins se déchirent, le plafond et les murs se rabattent vers nous) ; « LA FENÊTRE !!! » ; Erzo
  défonce la vitre d'un plongeon poing en avant (coup lourd sur le décor) ; ils plongent tous par le trou, un par un, chacun
  avec SA façon (Evan en éclair, Ashura se téléporte, Luna en salto, Hanane, Darky, Sasaki qui vole) ; la salle vide se
  referme comme une boîte, se plie en deux, en quatre, et la petite feuille pliée s'envole : derrière, la cour la nuit (sc. 11).

Géographie (#bienvenue, vue 'bienvenue' : tableau au fond au centre, deux fenêtres au fond à gauche (x -470…-220, d 160)) :
  tous au premier plan (d 0), de gauche à droite : Evan (d'abord au fond, à la fenêtre), Sasaki, Erzo, Darky, Luna, Ashura,
  Hanane (près du tableau). Evan vient se placer à gauche de Sasaki. Insert : cour au crépuscule (comme la sc. 6).
"""
import os, sys, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop  # noqa: F401  (en premier : les décors intérieurs s'enregistrent après celui de la cour)
from engine import kit, decor_interieurs as di, decor_ecole as de, ui
from engine import s10_pliage as P
from engine.director import FPS, ease
from engine.gfx import W, H

NOM = 's10'
N = 1350
MUSIQUE = 'assets/music/libres/08_espoir_remontee/rise_of_spirit.ogg'
BG_SALLE = di.bg('bienvenue', 'lampe')
X = dict(evan=-175.0, sasaki=-120.0, erzo=-62.0, darky=-8.0, luna=52.0, ashura=106.0, hanane=162.0)
FENETRE = (-470.0, -360.0, 56.0, 160.0)            # carreau de la fenêtre 1 (x0, x1, y0, y1), au fond (d 160)
RIM_M = dict(color='#cfe6ff', amt=0.8, light=(-1.0, 0.8), width=1, halo=0.35)
IMPACT = {'coup_de_pied_haut': 2, 'coup_de_pied_nonchalant': 2, 'glissade_tacle': 3, 'homing_attack': 3, 'moulinet_marteau': 6,
          'plongeon_poing_en_avant': 3}


def build(N=1500):
    D, S = kit.scene(images=N, vue=BG_SALLE, lumiere='lampe')
    cam = D.cam
    TL = D.kit['tl']
    TL.setdefault('blancs', [])
    TL['phrases'] = []
    CUR = dict(vue='salle')

    # ------------------------------------------------------------------ acteurs : la vidéo (sc. 6) d'abord, la salle ensuite
    VE = kit.acteur(D, 'evan', -150.0, face=1, pose='neutre_profil', contour=True)
    VM = kit.acteur(D, 'metallix', 40.0, face=-1, pose='garde', contour=False)
    VA = kit.acteur(D, 'ashura', -235.0, face=1, d=40.0, pose='garde_prete', contour=True)
    VL = kit.acteur(D, 'luna', -290.0, face=1, d=46.0, pose='en_garde', contour=True)
    VIDEO = (VE, VM, VA, VL)
    S.rim(VM, **RIM_M)
    A = {k: kit.acteur(D, k, x, face=-1, contour=True) for k, x in X.items()}
    E, SA, K, DK, LU, AS, HA = (A[k] for k in ('evan', 'sasaki', 'erzo', 'darky', 'luna', 'ashura', 'hanane'))
    SALLE = tuple(A.values())
    E.x, E.d = -395.0, 130.0; E.face = -1; E.pose('de_dos')
    SA.face = -1; SA.pose('honteux_tete_basse')
    K.pose('blase_yeux_mi_clos'); DK.face = -1; DK.pose('neutre')
    LU.pose('bras_croises_tete_baissee'); AS.pose('bras_croises'); HA.pose('regard_en_coin')

    # ------------------------------------------------------------------ outils
    def sfx(nom, vol=1.0, f=None, at=None, coup=None, **kw):
        return kit.sfx(D, nom, vol, at=at, f=f, coup=coup, **kw)

    def montre(*acts):
        keep = set(acts)
        for a in VIDEO + SALLE: a.visible = a in keep

    def vue(nom):
        if nom == CUR['vue']: return
        if nom == 'salle': kit.decor(D, BG_SALLE)
        else: kit.decor(D, 'cour', 'crepuscule')
        CUR['vue'] = nom

    def coupe(label, cx, cy, z, plan='action', hc=30.0, pousse=1.03, duree=60, nom_vue=None, roll=0.0):
        kit._annule_triche(D)
        if nom_vue: vue(nom_vue)
        kit._coupe(D, plan, label, cx, cy, z, hc, duree, pousse is not None, pousse or 1.0, roll=roll)

    def kp(fn, *args, nom_vue='salle', **kw):
        vue(nom_vue)
        return fn(D, *args, **kw)

    def keep(e):
        if isinstance(e, tuple):
            for x in e: x['keep'] = True
        elif e is not None: e['keep'] = True
        return e

    def white(n=1):
        if TL['blancs'] and D.f - TL['blancs'][-1]['image'] < 90:
            kit.avertir(D, f'blanc refusé à {D.f} (trop près du précédent)'); return None
        TL['blancs'].append(dict(image=D.f, images=n))
        return D.fx('flash', n, 'top', color=(255, 255, 255), alpha=1.0, curve='hold')

    def secousse(amp, n, k=0.7):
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
        kit.maintenant(D, g(), 'fx')

    def suivre(a, b, n, k=0.22, dx=10.0):
        """la caméra (sans zoom) glisse pour garder le milieu des deux persos au centre"""
        def g():
            for i in range(n):
                cam.cx += ((a.x + b.x) / 2 + dx - cam.cx) * k
                yield 1
        return kit.maintenant(D, g(), 'fx')

    def handheld(n, amp=5.0, seed=3):
        """caméra à l'épaule (le téléphone de Sasaki)"""
        def g():
            r = np.random.default_rng(seed)
            ph = r.random(4) * 6
            for i in range(n):
                cam.jx = amp * math.sin(i * 0.37 + ph[0]) + 0.5 * amp * math.sin(i * 0.91 + ph[1])
                cam.jy = 0.7 * amp * math.sin(i * 0.29 + ph[2]) + 0.4 * amp * math.sin(i * 1.13 + ph[3])
                yield 1
            cam.jx = cam.jy = 0.0
        kit.maintenant(D, g(), 'fx')

    TINT = {'W': dict(sil=(250, 252, 255)), 'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 52)),
            'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26))}

    def teinte(V, seq='Wrq'):
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        kit.maintenant(D, g(), 'fx')

    def att_x(Att, spec, Vic, side, lo=3, far=170.0):
        """x de Att (du côté `side` de Vic : -1 = à gauche) où l'image `spec` de Att touche Vic AU PIXEL"""
        sv = (Att.gk, Att.faces, Att.air, Att.x)
        Att.pose(*spec)
        best = None
        for k_ in range(int(far * 4)):
            Att.x = Vic.x + side * (far - k_ * 0.25)
            if S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic) >= lo:
                best = Att.x; break
        Att.raw(*sv[:3]); Att.x = sv[3]
        return best if best is not None else Vic.x + side * 20.0

    def point_contact(Att, Vic, yfrac):
        ax0, ax1, _, _ = kit.bbox(Att)
        vx0, vx1, vy0, vy1 = kit.bbox(Vic)
        xa = ax1 if Att.face > 0 else ax0
        x = min(max(xa, vx0 + 2), vx1 - 2)
        return x, vy0 + (vy1 - vy0) * yfrac

    def poussiere(V, n, sens, every=2, kind='skid'):
        emettre(n, every, lambda i: D.fx('puff', 14, 'over', x=V.x - sens * 4, y=0, kind=kind if i < n * 0.6 else 'dust_s', scale=1.0,
                                         flip=sens < 0, vx=0.5 * sens))

    POIDS = {1: dict(ant=1, hs=3, shake=15, kdec=0.6, star=0.6, recul=0.3, rdur=4),
             2: dict(ant=2, hs=5, shake=30, kdec=0.65, star=0.9, recul=0.9, rdur=6),
             3: dict(ant=3, hs=7, shake=60, kdec=0.7, star=1.2, recul=1.3, rdur=9)}

    def frappe(Att, anim, Vic, poids, yfrac=0.55, hurt=None, after=None, core=False, son=(), recul=None, voix=None, scheme='blue',
               halo=False, coupe_x2=None, note='', star=None, puff=None, depuis=None, fin_anim=True):
        """UN coup au contact du pixel, recette de son poids (analysis/ref_combat.md §2.3) : anticipation, image de contact,
        arrêt sur image (secousse qui décroît, étoile dans le sens du coup, teinte de la victime), recul / glissade.
        Générateur : rend la main à la fin de l'arrêt (le recul et la fin de l'animation continuent en tâche).
        depuis = x de départ : l'attaquant fonce de là jusqu'au contact pendant l'anticipation (jamais à reculons) ;
        fin_anim=False : la fin de l'animation est gérée par l'appelant (ex. la homing attack qui traverse la victime)."""
        imp = IMPACT[anim]
        side = -1 if Att.x < Vic.x else 1
        Att.face = -side
        rc = POIDS[poids]
        xc = att_x(Att, (anim, imp), Vic, side)
        x_dep = depuis if (depuis is not None and (depuis - xc) * side > 0) else xc
        nfr = Att.sh.anim(anim)['frames']
        n_ant = imp - 1 + rc['ant']
        k_t = 0
        for k_ in range(imp):
            Att.pose(anim, k_)
            for j_ in range(rc['ant'] if k_ == imp - 1 else 1):
                Att.x = x_dep + (xc - x_dep) * (k_t / n_ant) ** 1.4      # accélère jusqu'au contact
                k_t += 1
                yield 1
        Att.x = xc
        Att.pose(anim, imp)
        if coupe_x2: coupe_x2()                      # coupe AVANT les effets (une coupe arrête les effets en cours)
        x, y = point_contact(Att, Vic, yfrac)
        hv = kit.hauteur_debout(Vic)
        ang = 0 if Att.face > 0 else 180
        kit.impact(D, Att, Vic, poids + 1, note=note)
        D.fx('hit', 6 + poids, x=x, y=y, r=(star or rc['star']) * hv * 0.5, scheme=scheme, ang=ang, streaks=5 + 3 * poids)
        D.fx('sparks', 10 + 2 * poids, x=x, y=y, n=6 + 5 * poids, speed=4 + 2 * poids, scheme=scheme, ang=ang, spread=70 + 30 * poids)
        if poids >= 2: D.fx('puff', 10, x=x, y=y, kind='white_m', scale=puff or (0.8 + 0.3 * poids))
        if poids >= 3:
            D.fx('lines_d', 9, 'screen', ang=ang, n=7, speed=60, len=420, thick=5, alpha=0.75, fadeout=4)
            D.fx('ring', 9, x=x, y=y, r0=5, r1=hv * 1.3, flat=1.0, width=3.0)
        if halo: D.fx('s10_halo', 6, 'under', x=Vic.x, y=Vic.y + hv * 0.5, r=hv * 1.0)
        if hurt: Vic.pose(*hurt) if isinstance(hurt, tuple) else Vic.pose(hurt)
        teinte(Vic, 'W' + 'rq'[:1 + (poids >= 2)])
        if core: S.core_blip(VM, dur=7 if poids < 3 else 4, peak=1.0) if poids < 3 else S.core(VM, 1.0, dur=1)
        for (nom_, vol_, cp) in son:
            sfx(nom_, vol_, f=D.f, at=Vic, coup=cp)
        if voix: sfx(voix, 0.5, f=D.f, at=Vic)
        secousse(rc['shake'], rc['hs'] + 2, rc['kdec'])
        yield from D.hitstop(rc['hs'])
        dx = (-side) * (recul if recul is not None else rc['recul']) * hv
        if abs(dx) > 0.5: D.go(D.move(Vic, dx=dx, dur=rc['rdur'], e='out3'))
        if poids >= 2 and abs(dx) > 0.5: poussiere(Vic, rc['rdur'] + 4, 1 if dx > 0 else -1)

        def fin():
            if imp + 1 < len(nfr):                       # la fin de l'animation, jouée (jamais une image isolée)
                Att.play(anim, fps=24, loop='once', start=imp + 1)
                yield len(nfr) - imp - 1
            if after: Att.pose(after)
        if fin_anim: D.go(fin())

    def ambiance_salle(n):
        """poussière dans le rayon de la lampe + grains en suspension (gardés à travers les coupes de la salle)"""
        return [keep(D.fx('motes', n, 'over', n=26, kind='dust', alpha=0.45)), keep(di.poussiere(D, n, 'bienvenue'))]

    def stop(es):
        for e in es or ():
            if e is not None: e['dur'] = max(0, D.f - e['t0'])

    def craie_eclair(n, texte, debut, duree, doigt):
        return D.fx('s10_craie', n, 'over', texte=texte, debut=debut, duree=duree, fx=doigt[0], fy=doigt[1], bg=dict(BG_SALLE))

    def doigt(a):
        x0, x1, y0, y1 = kit.bbox(a)
        return (x1 - 1 if a.face > 0 else x0 + 1), y0 + (y1 - y0) * 0.62

    # ================================================================== DÉROULÉ
    def main():
        montre(*SALLE)
        amb = ambiance_salle(D.N)
        kit.sfx(D, 'ambiance/interieur/bourdonnement_piece_01', 0.35, dur=N / FPS, fi=0.3, fo=0.2)
        kit.sfx(D, 'ambiance/interieur/horloge_tic_tac_01', 0.32, dur=9.0, fi=0.2, fo=1.2)

        # ---------------------------------------------------------- A. Evan s'excuse (≈ 9 s)
        TL['phrases'].append(dict(image=D.f, nom='A : Evan amer, puis il s\'excuse'))
        coupe('PL #bienvenue : Evan à la fenêtre', -150.0, cam.cyg(2.5) + 4, 2.5, plan='large', duree=32, pousse=1.03)
        yield 30
        E.x, E.d, E.face = -228.0, 0.0, 1
        E.pose('regarde_en_bas')
        kp(kit.gros_plan, E, duree=58)
        yield kit.replique(D, 'evan', 'Personne y touchera… Tu parles.', acteur=E)
        # il va vers Sasaki (plan à deux : il entre, s'arrête, s'excuse)
        E.x = -250.0
        kp(kit.plan_a_deux, E, SA, duree=16)
        E.play('marche', fps=16, loop='loop')
        sfx('ambiance/pas/pas_chaussures_parquet_01', 0.5, at=E, dur=0.45, fo=0.15)
        yield from D.join(D.go(D.move(E, x=X['evan'], dur=10, e='out')))
        E.pose('gene_main_derriere_la_tete')
        yield 4
        kp(kit.champ, E, SA, duree=68)
        yield kit.replique(D, 'evan', "Pardon. C'est pas toi le méchant.", acteur=E)
        kp(kit.contrechamp, SA, E, duree=66)
        yield kit.replique(D, 'sasaki', "J'voulais juste vous offrir du nitro…", acteur=SA, pose='gene_mains_jointes')
        K.face = -1
        kp(kit.gros_plan, K, duree=44)
        yield kit.replique(D, 'erzo', 'On sait, gros.', acteur=K, pose='neutre_3_4_calme')
        SA.pose('de_face_neutre'); E.pose('neutre_profil'); E.face = 1

        # ---------------------------------------------------------- B. la vidéo de Sasaki (≈ 8 s)
        TL['phrases'].append(dict(image=D.f, nom='B : la vidéo de Sasaki (noyau, viseur)'))
        DK.face = -1
        kp(kit.gros_plan, DK, duree=48)
        r = kit.replique(D, 'darky', 'Sasaki a tout filmé. Regardez.', acteur=DK, pose='main_tendue')
        yield r - 6
        # INSERT 1 : la rafale, vitesse normale
        stop(amb)
        montre(*VIDEO)
        VE.x, VE.face = -150.0, 1; VE.pose('neutre_profil'); VM.x, VM.face = 40.0, -1; VM.pose('garde'); VM.core = None
        z0 = 6.0
        coupe('INSERT vidéo : la rafale (x1)', -45.0, 18.0, z0, plan='insert', nom_vue='cour', hc=28.0, duree=60, pousse=1.04)
        suivi = suivre(VE, VM, 44)
        n_ins = 46
        # le lecteur dure jusqu'au ralenti (raccourci après la homing attack) : jamais un trou dans l'habillage de la vidéo
        lect = D.ui('s10_lecteur', n_ins + 40, vitesse='x1', prog=(0.42, 0.46 + 0.04 * 40 / n_ins), tc0=96.0)
        handheld(n_ins + 60, amp=5.0, seed=11)
        sfx('ambiance/vent/vent_parc_01', 0.3, dur=4.2, fi=0.1, fo=0.3)
        yield 3
        kit.replique(D, 'darky', "Là. À chaque copie, ça s'allume.", acteur=DK)
        # Evan fonce (sprint en 4 images, traînée)
        VE.play('sprint', fps=24, loop='loop'); VE.trail_n = 5
        xa = att_x(VE, ('coup_de_pied_haut', 2), VM, -1)
        D.fx('streak', 6, 'under', x=VE.x, y=VE.y + 16, x2=xa, y2=VE.y + 16, w=5, scheme='blue', alpha=0.75)
        sfx('combat/whoosh/dash_ultra_rapide_01', 0.7, at=VE)
        yield from D.join(D.go(D.move(VE, x=xa - 18, dur=4, e='lin')))
        VE.trail_n = 0
        # 1 : coup de pied haut (léger), le noyau s'allume
        yield from frappe(VE, 'coup_de_pied_haut', VM, 1, yfrac=0.78, hurt='recule_en_fente', core=True,
                          son=[('combat/coups/coup_leger_fouette_03', 0.9, 2), ('combat/metal/metal_clank_02', 0.45, None)],
                          note='vidéo : coup de pied haut, le noyau s\'allume')
        yield 3
        VM.pose('garde')
        # 2 : coup de pied nonchalant (léger)
        yield from frappe(VE, 'coup_de_pied_nonchalant', VM, 1, yfrac=0.6, hurt='recule_en_fente', core=True,
                          son=[('combat/coups/coup_sec_leger_02', 0.9, 2), ('combat/metal/metal_clank_05', 0.4, None)],
                          note='vidéo : coup de pied nonchalant', depuis=VE.x)
        yield 3
        VM.pose('garde')
        # 3 : glissade tacle (moyen) : il le fauche ; le téléphone zoome d'un coup (recadrage dans le plan, comme un vrai film amateur)
        cam.to(4, 'out', zmul=1.10)
        yield from frappe(VE, 'glissade_tacle', VM, 2, yfrac=0.18, hurt='recule_en_fente', core=True,
                          son=[('combat/coups/coup_poing_moyen_02', 1.0, 3), ('combat/chutes/glissade_terre_01', 0.5, None)],
                          note='vidéo : glissade tacle', depuis=VE.x)
        yield 4
        VM.pose('garde')
        # 4 : homing attack (LOURD) : verrouillage, il plonge depuis le tacle, blanc 1 image, coupe x1,6, arrêt, secousse, halo,
        #     puis il TRAVERSE Metallix (catalogue : la comète et la boule continuent au-delà de l'ennemi) et Metallix glisse
        D.fx('homing_lock', 6, x=VM.x, y=VM.y + 18, r=14)
        sfx('combat/whoosh/whoosh_lourd_03', 0.8, at=VE)
        yield 2
        zc = 12.0                                 # coupe x1,75 sur le coup lourd (ref_combat §2.3 : coupe x2 + 1 image blanche)

        def x2():
            suivi.alive = False
            coupe('INSERT vidéo : homing attack (coupe x1,75)', VM.x - 4, VM.y + 20, zc, plan='insert', hc=30.0, pousse=1.0, duree=8)
            white(1)                                 # après la coupe (une coupe arrête les effets en cours)
        yield from frappe(VE, 'homing_attack', VM, 3, yfrac=0.5, hurt='recule_en_fente', core=True, halo=True, recul=0.0,
                          son=[('combat/coups/coup_poing_tres_lourd_02', 1.0, 4), ('combat/whoosh/whoosh_lourd_07', 0.6, None),
                               ('combat/metal/metal_clang_fonte_03', 0.6, None)],
                          voix='voix/metallix/metallix_douleur_02', coupe_x2=x2, note='vidéo : homing attack (lourd), projection',
                          star=0.85, puff=0.7, depuis=VE.x, fin_anim=False)   # plan serré : la victime reste lisible sous l'éclair
        # ralenti x0,25 : la glissade avance au quart de sa vitesse, le noyau reste allumé ; puis PAUSE
        t_l = D.f - lect['t0']
        lect['dur'] = t_l
        pr_l, tc_l = 0.42 + 0.04 * t_l / n_ins, 96.0 + t_l / FPS          # la lecture reprend là où elle était
        n_slow = 14
        D.ui('s10_lecteur', n_slow, vitesse='x0,25', prog=(pr_l, pr_l + 0.002), tc0=tc_l, tc_rate=0.25)
        hv = kit.hauteur_debout(VM)
        D.go(D.move(VM, dx=1.3 * hv * 0.32, dur=n_slow, e='lin'))
        poussiere(VM, n_slow, 1, every=4)
        VE.x = VM.x + 1.0 * hv; VE.pose('homing_attack', 4)               # la comète, déjà de l'autre côté de Metallix
        D.go(D.move(VE, dx=0.7 * hv, dur=n_slow, e='lin'))

        def boule():
            yield n_slow // 2
            VE.pose('homing_attack', 5)                                    # la boule allongée (figée ensuite par la pause)
        D.go(boule())
        cam.to(n_slow, 'lin', cx=VM.x + 8, zmul=1.03)
        sfx('puissance/charge/descente_puissance_02', 0.45, dur=0.6, fo=0.2)
        yield n_slow
        # PAUSE + gros plan sur le noyau : le cercle rouge se dessine
        D.ui('s10_lecteur', 44, vitesse='pause', prog=(pr_l + 0.002, pr_l + 0.002), tc0=tc_l + n_slow / FPS * 0.25, tc_rate=0.0)
        S.core(VM, 1.0, dur=1)
        cxc, cyc = VM.sh.core_point(VM.gk, VM.faces, VM.air)
        kx, ky = VM.x + VM.face * cxc, VM.y + cyc
        zt = 15.0
        coupe('INSERT pause : le noyau', kx - 0.12 * W / zt, ky + 0.02 * H / zt, zt, plan='insert', pousse=1.05, duree=44)
        sfx('tech/clavier/clic_bouton_01', 0.5)
        yield 3
        D.fx('s10_cercle', 41, 'top', x=kx, y=ky, r=105.0, trace=9, a0=130)
        sfx('ambiance/papier/papier_froisse_02', 0.35, dur=0.4, fo=0.1)
        yield kit.replique(D, 'darky', 'Son noyau.', acteur=DK, dur=40)
        # INSERT 3 : plus loin dans la vidéo, le viseur : une cible à la fois
        VM.x, VM.face = 50.0, -1; VM.pose('index_leve'); S.core(VM, 0.15, dur=1)
        VE.x, VE.face = -45.0, 1; VE.pose('neutre_profil')
        VA.x, VL.x = -118.0, -160.0
        VA.pose('garde_prete'); VL.pose('en_garde')
        z3 = 5.6                                     # persos >= 110 px (le plan dure 2,6 s)
        coupe('INSERT vidéo : le viseur (une cible)', -56.0, 24.0, z3, plan='insert', hc=30.0, pousse=1.04, duree=80)
        n3 = 78
        D.ui('s10_lecteur', n3, vitesse='x1', prog=(0.61, 0.66), tc0=131.0)
        x0m, x1m, y0m, y1m = kit.bbox(VM)
        eye = ((x0m + (x1m - x0m) * 0.36) if VM.face < 0 else (x1m - (x1m - x0m) * 0.36), y1m - (y1m - y0m) * 0.13)
        kit.replique(D, 'darky', 'Et regardez le viseur : une cible à la fois.', acteur=DK)
        D.fx('s10_viseur', 38, 'over', x=VE.x, y=VE.y + 17, r=19, ex=eye[0], ey=eye[1])
        sfx('tech/scan/balayage_radio_03', 0.45, dur=0.8, fo=0.2)
        sfx('tech/bips/gache_electrique_01', 0.4, f=D.f + 3)
        yield 10
        D.fx('s10_cercle', 28, 'top', x=VE.x, y=VE.y + 17, r=118.0, trace=8, a0=100)
        yield 28
        # il saute sur Ashura : le viseur QUITTE Evan
        D.fx('s10_viseur', n3 - 38, 'over', x=VA.x, y=VA.y + 18, r=19, ex=eye[0], ey=eye[1])
        sfx('tech/bips/gache_electrique_02', 0.45)
        VM.pose('main_tendue')
        yield 9
        D.fx('s10_cercle', n3 - 47, 'top', x=VA.x, y=VA.y + 18, r=112.0, trace=8, a0=80)
        yield n3 - 47
        S.core(VM, 0.0, dur=1)

        # ---------------------------------------------------------- C. le plan (≈ 18 s)
        TL['phrases'].append(dict(image=D.f, nom='C : le plan'))
        montre(*SALLE)
        cam.jx = cam.jy = 0.0
        amb = ambiance_salle(D.N - D.f)
        TL['musique_entre'] = D.f
        AS.face = -1; HA.face = -1
        HA.x = 150.0
        txt = 'LA COUR, PUIS LA TOUR\nSASAKI EN HAUT\n= IL DÉBRANCHE L\'APPLI'
        n_txt = 150
        tab = keep(di.tableau(D, N - D.f, txt, debut=8, duree=n_txt))
        HA.pose('eclair_du_doigt', 1); HA.face = -1
        AS.pose('explique_main_tendue')
        zc1 = 4.3                                    # Ashura et Hanane >= 110 px, le tableau entier dans le cadre
        coupe('PM Ashura + Hanane au tableau', 112.0, 44.0, zc1, plan='deux', hc=40.0, pousse=1.04, duree=44, nom_vue='salle')
        e_cr = craie_eclair(n_txt + 12, txt, 8, n_txt, doigt(HA))
        e_cr['keep'] = True
        sfx('puissance/electricite/arc_continu_01', 0.30, f=D.f + 8, dur=n_txt / FPS, fi=0.1, fo=0.3)
        sfx('puissance/electricite/decharge_tesla_01', 0.35, f=D.f + 8)
        yield 3
        r = kit.replique(D, 'ashura', "La tour est de l'autre côté de la cour.", acteur=AS)
        yield 40
        kp(kit.gros_plan, AS, duree=r - 40)
        yield r - 40
        LU.face = -1
        kp(kit.gros_plan, LU, duree=50)
        r = kit.replique(D, 'luna', "On emmène Sasaki en haut, il débranche l'appli.", acteur=LU, pose='idee_index_leve')
        yield 46
        # le tableau, la craie qui s'écrit (insert court)
        zt2 = 7.4                                    # le tableau remplit le cadre (les têtes de la classe sortent par le bas)
        coupe('INSERT tableau : le plan', 18.0, 101.0, zt2, plan='insert', hc=90.0, pousse=1.04, duree=40)
        yield r - 46
        e_cr['dur'] = D.f - e_cr['t0']
        HA.pose('neutre_poings_sur_hanches')
        kp(kit.gros_plan, DK, duree=66)
        r = kit.replique(D, 'darky', "Et j'ai ce qu'il faut au garage.", acteur=DK, pose='sourire_moqueur')
        yield r - 30
        D.ui('s10_image', 42, x=W * 0.05, y=H * 0.05, k=5)
        sfx('tech/notifications/pop_instrument_01', 0.6)
        sfx('tech/notifications/jingle_metallophone_01', 0.35, f=D.f + 3)
        yield 42
        E.face = 1
        kp(kit.gros_plan, E, duree=52)
        yield 2
        yield kit.replique(D, 'evan', "Pourquoi t'as un garage ?", acteur=E, pose='choque')
        kp(kit.gros_plan, DK, duree=44)
        cam.shake(10, 10)
        yield kit.replique(D, 'darky', 'POUR LES BEST-OF.', acteur=DK, pos='cri', geste='crie_poings_leves', fps=8, apres='poings_au_ciel_dents_serrees')
        # Sasaki et ses trucs : le marteau tourne… et sonne Erzo
        SA.face = 1; K.face = -1
        SA.pose('de_face_content_poings')
        kp(kit.plan_a_deux, SA, K, duree=70)
        r = kit.replique(D, 'sasaki', 'Et moi j\'ai bricolé des trucs !', acteur=SA)
        yield 30
        SA.face = 1
        yield from frappe(SA, 'moulinet_marteau', K, 1, yfrac=0.86, hurt='douleur_encaisse', scheme='white',
                          son=[('combat/metal/metal_clank_07', 0.9, 2), ('combat/coups/claque_03', 0.6, None)],
                          voix='voix/combat_hommes/coup_recu_homme_03', note='gag : le marteau de Sasaki sur la tête d\'Erzo')
        yield 6
        SA.pose('oups_main_devant_la_bouche')
        yield max(2, r - 30 - 12)
        K.pose('colere_garde_face')
        # Evan : on reste collés
        for a, p_ in ((SA, 'motive_poing_leve'), (DK, 'poing_leve'), (LU, 'en_garde'), (AS, 'poings_serres'), (HA, 'neutre_poings_sur_hanches'),
                      (K, 'neutre_garde_profil'), (E, 'pointe_du_doigt_dynamique')):
            a.pose(p_)
        SA.x = X['sasaki']; K.x = X['erzo']
        E.face = 1; SA.face = -1; K.face = -1; DK.face = -1; LU.face = -1; AS.face = -1; HA.face = -1
        kp(kit.plan_groupe, E, SA, K, DK, LU, AS, HA, duree=46)
        r = kit.replique(D, 'evan', 'On reste collés. Une cible à la fois, il a dit ?', acteur=E)
        yield 46
        kp(kit.plan_a_deux, LU, AS, duree=r - 46)
        yield r - 46
        kp(kit.gros_plan, E, duree=30)
        TL['sommet'] = D.f
        r = kit.replique(D, 'evan', 'Alors personne joue perso.', acteur=E, pose='poing_leve_victoire')
        yield 30
        K.face = -1
        kp(kit.gros_plan, K, duree=r - 30)
        K.play('poings_entrechoques', fps=14, loop='once')
        sfx('combat/coups/coup_sec_leger_04', 0.8, f=D.f + 4, at=K)
        D.fx('sparks', 8, delay=4, x=K.x - 4, y=K.y + 22, n=8, speed=4, scheme='fire', ang=90, spread=180)
        yield r - 30

        # ---------------------------------------------------------- D. la menace (≈ 9 s)
        TL['phrases'].append(dict(image=D.f, nom='D : la menace, la salle se plie'))
        TL['musique_coupe'] = D.f
        sfx('combat/sol/craquement_sec_02', 1.0)
        sfx('tech/notifications/ding_instrument_grave_01', 0.7)
        sfx('puissance/electricite/ampoule_gresille_01', 0.5, dur=1.0, fo=0.3)
        D.ui('notify', 70, who='metallix', title='Metallix', text='a désarchivé #bienvenue.')
        for a, p_ in ((E, 'sursaut'), (SA, 'sursaut'), (DK, 'surprise_main_tendue'), (LU, 'surprise_de_face'), (AS, 'surprise'),
                      (HA, 'leve_la_tete'), (K, 'regarde_en_haut_fixe')):
            a.pose(p_)
        kp(kit.plan_groupe, E, SA, K, DK, LU, AS, HA, duree=34, pousse=1.0)
        emettre(10, 2, lambda i: D.fx('flash', 1, 'screen', color=(0, 0, 0), alpha=0.45))
        secousse(14, 6, 0.7)
        yield 30
        # au tableau : « … est en train d'écrire… » puis le message, en rouge, par-dessus le plan
        zt3 = 5.2
        coupe('tableau : Metallix écrit', 0.0, 104.0, zt3, plan='insert', hc=96.0, pousse=1.05, duree=56)
        mur = keep(D.fx('s10_mur', N - D.f, 'under', t_msg=22, bg=dict(BG_SALLE), texte="J'ai lu le plan.\nIl est mignon."))
        sfx('tech/clavier/clavier_rapide_04', 0.35, dur=0.7, fo=0.1)
        yield 22
        sfx('tech/glitch/interference_hf_02', 0.55, dur=0.9, fo=0.2)
        r = kit.replique(D, 'metallix', "J'ai lu le plan. Il est mignon.", acteur=None)
        yield 34
        kp(kit.gros_plan, SA, duree=r - 34)
        SA.pose('recule_effraye')
        yield r - 34
        # la salle se plie : les coins se déchirent, le plafond et les murs se rabattent vers nous
        TL['pliage'] = D.f
        sfx('ambiance/portes/porte_grincement_01', 0.9, dur=1.6, fo=0.3)
        sfx('puissance/grondements/grondement_sol_01', 0.8, dur=3.0, fi=0.05, fo=0.6)
        sfx('ambiance/papier/papier_froisse_01', 0.8)
        for a, p_ in ((SA, 'se_protege_peur'), (DK, 'crie_de_rage'), (LU, 'cri_choc_comique_mains_levees'), (AS, 'recul_effraye'),
                      (HA, 'main_levee_pres_du_visage'), (K, 'colere_garde_face')):
            a.pose(p_)
        E.pose('sursaut')
        kp(kit.plan_groupe, E, SA, K, DK, LU, AS, HA, duree=26, pousse=1.0)
        keep(P.pliage(D, 26, {'haut': [(0, 0), (6, 22, 'out'), (26, 55, 'io')], 'droite': [(4, 0), (26, 42, 'io')]}, coins_t0=2,
                      xL=0.12, xR=0.86, yT=0.18, yB=0.86))
        secousse(26, 10, 0.75)
        yield 26
        E.face = -1
        kp(kit.gros_plan, E, duree=30)
        keep(P.pliage(D, 30, {'haut': [(0, 50), (30, 78, 'io')], 'droite': [(0, 40), (30, 68)]}, coins_t0=-40,
                      xL=0.08, xR=0.80, yT=0.16, yB=0.88))
        secousse(12, 8, 0.8)
        yield kit.replique(D, 'evan', 'LA FENÊTRE !!!', acteur=E, pos='cri', pose='pointe_du_doigt', dur=30)
        # la vitre : Erzo la défonce d'un plongeon poing en avant (coup lourd sur le décor)
        montre(K)
        fx0, fx1, fy0, fy1 = FENETRE
        wx, wy = (fx0 + fx1) / 2, (fy0 + fy1) / 2
        zw = 5.8                                     # assez serré pour que les plongeurs fassent >= 110 px au départ
        coupe('la fenêtre : Erzo la défonce', wx + 26, 88.0, zw, plan='action', hc=70.0, pousse=1.05, duree=70)
        t_w0 = D.f
        pl_w = keep(P.pliage(D, 66, {'haut': [(0, 55), (66, 110, 'in')], 'droite': [(0, 40), (44, 80, 'io'), (66, 130, 'in')],
                                     'gauche': [(20, 0), (66, 60, 'in')]}, coins_t0=-40, xL=0.10, xR=0.84, yT=0.12, yB=0.92))
        K.x, K.y, K.d, K.face = wx + 70, 12.0, -50.0, -1
        K.play('plongeon_poing_en_avant', fps=14, loop='once'); K.noblur = True
        sfx('voix/combat_hommes/cri_attaque_homme_02', 0.6, at=K)
        sfx('combat/whoosh/whoosh_lourd_09', 0.8, at=K)
        D.go(D.move(K, x=wx + 6, y=wy - 20, dur=7, e='in'))
        D.go(D.tween(K, 'd', 150.0, 7, 'in'))
        yield 7
        kit.impact(D, K, 'vitre', 4, note='Erzo défonce la vitre (coup lourd sur le décor)')
        white(1)
        trou = keep(D.fx('s10_trou', N - D.f, 'under', rect=FENETRE, dd=160.0, bg=dict(BG_SALLE), fond_dx=520.0, fond_dy=70.0,
                         fond_mul=0.95))
        sfx('combat/coups/coup_poing_tres_lourd_01', 1.0, coup=4)
        sfx('puissance/verre/verre_fracas_01', 1.0)
        sfx('puissance/verre/eclats_retombent_02', 0.7, f=D.f + 6)
        D.fx('hit', 9, x=wx, y=wy, r=40, scheme='white', ang=150, streaks=20, d=150.0)
        D.fx('sparks', 22, x=wx, y=wy, n=40, speed=9, scheme='cyan', ang=150, spread=200, d=150.0, g=0.4)
        D.fx('ring', 10, x=wx, y=wy, r0=8, r1=90, flat=1.0, width=3.0, d=150.0)
        D.fx('lines_r', 8, 'screen', sx=W / 2, sy=H * 0.45, n=60, inner=0.3, alpha=0.7, fadeout=4)
        secousse(60, 9, 0.7)
        yield from D.hitstop(6)
        K.visible = False
        yield 4
        # ils plongent tous par le trou, chacun avec SA façon
        TL['fuite'] = D.f
        plongeurs = [(E, 'sprint', 2, 'combat/whoosh/dash_ultra_rapide_03', 'blue'), (LU, 'salto', 5, 'combat/whoosh/whoosh_moyen_04', 'fire'),
                     (AS, None, 4, 'puissance/teleportation/teleport_whoosh_01', 'red'), (HA, 'court', 4, 'combat/whoosh/whoosh_rapide_02', 'green'),
                     (DK, 'saute', 5, 'combat/whoosh/whoosh_moyen_06', 'fire'), (SA, 'vol_en_avant', 4, 'combat/whoosh/whoosh_rapide_04', 'gold')]
        for i, (a, anim, gap, snd, sch) in enumerate(plongeurs):
            a.visible = True; a.noblur = True
            a.x, a.y, a.d, a.face = wx + 140 - 30 * (i % 2), 4.0, -70.0, -1
            if a is AS:                                  # Ashura ne court pas : il se téléporte devant le trou
                a.x, a.y, a.d = wx + 4, wy - 26, 140.0
                a.play('chaos_control_reapparition_sol', fps=20, loop='once')
                D.fx('flash', 2, 'over', color=(80, 60, 255), alpha=0.35)
                D.fx('ring', 8, x=a.x, y=a.y + 16, r0=4, r1=40, flat=1.0, width=2.0, d=140.0, color=(90, 70, 255))
                sfx(snd, 0.7, at=a)
                sfx('puissance/teleportation/apparition_claque_01', 0.6, f=D.f + 1, at=a)
                yield gap
                a.visible = False
                continue
            a.play(anim, fps=20, loop='loop' if anim in ('sprint', 'court', 'vol_en_avant') else 'once')
            a.trail_n = 4 if a is E else 2
            nn = 4 if a is E else 6
            D.go(D.move(a, x=wx + 2, y=wy - 30, dur=nn, e='in'))
            D.go(D.tween(a, 'd', 150.0, nn, 'in'))
            if a is E: D.fx('streak', 5, 'over', x=a.x, y=a.y + 16, x2=wx, y2=wy - 14, w=12, scheme='blue', alpha=0.85)
            sfx(snd, 0.7, at=a)

            def cache(a=a, nn=nn):
                yield nn
                a.visible = False; a.trail_n = 0
            D.go(cache())
            yield gap
        sfx('ambiance/papier/page_tournee_03', 0.8)
        yield max(1, t_w0 + 66 - D.f)
        # la salle vide se referme comme une boîte, se plie en deux, en quatre, s'envole : derrière, la cour la nuit
        montre()
        TL['refermee'] = D.f
        zl = 2.6
        coupe('la salle vide se referme', -60.0, cam.cyg(zl) + 10, zl, plan='large', pousse=None, duree=10)
        n_f = D.N - D.f
        keep(P.pliage(D, n_f, {'droite': [(0, 130), (10, 180, 'in')], 'haut': [(0, 110), (12, 180, 'in')],
                               'bas': [(2, 0), (16, 180, 'in')], 'gauche': [(0, 60), (19, 180, 'in')]},
                      mode='seul', coins_t0=-40, xL=0.25, xR=0.75, yT=0.25, yB=0.75,
                      suite=[dict(cote='gauche', cles=[(22, 0), (31, 180, 'in')], rect=(0.25 * W, 0.25 * H, 0.5 * W, 0.75 * H)),
                             dict(cote='haut', cles=[(33, 0), (41, 180, 'in')], rect=(0.5 * W, 0.25 * H, 0.75 * W, 0.5 * H))],
                      envol=[(43, 0.0), (n_f - 2, 1.0, 'in')]))
        for k_, t_ in enumerate((0, 6, 10, 16, 19)):
            sfx('combat/whoosh/whoosh_tissu_0%d' % (1 + k_ % 3), 0.6, f=D.f + t_)
        sfx('ambiance/papier/livre_ferme_01', 1.0, f=D.f + 19)
        sfx('ambiance/papier/page_tournee_01', 0.8, f=D.f + 30)
        sfx('ambiance/papier/page_tournee_05', 0.8, f=D.f + 40)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.7, f=D.f + 44, dur=1.4, fo=0.4)
        sfx('ambiance/nuit/grillons_01', 0.45, f=D.f + 44, dur=(n_f - 44) / FPS, fi=0.3)
        secousse(30, 6, 0.7)
        TL['fin_main'] = D.f
        yield D.N

    D.run(main())
    # musique : entre sous le plan (le sommet du morceau, 22,6 s, sur « Alors personne joue perso. ») ; coupée net au craquement
    fe, fs, fc = TL['musique_entre'], TL['sommet'], TL['musique_coupe']
    deb = PAD_S + 22.6 - fs / FPS
    kit.musique(D, musique_pad(), debut_s=deb, db=0, fondu_in=0.6, fondu_out=0.05, credit=CREDIT_MUS,
                cles=[(0, -60), (fe - 1, -60), (fe, -4), (fs - 40, -2), (fs, 0), (fc - 1, 0), (fc, -60)])
    return D


PAD_S = 15.0
CREDIT_MUS = ("« Rise of Spirit » par Alexandr Zhelanov (https://soundcloud.com/alexandr-zhelanov) — CC-BY 3.0, OpenGameArt "
              "(https://opengameart.org/content/rise-of-spirit)")


def musique_pad():
    """le morceau précédé de PAD_S s de silence (work/s10/) : son sommet (22,6 s) peut tomber où la scène le veut"""
    import subprocess
    out = os.path.join(ROOT, 'work', 's10', 'rise_of_spirit_pad.wav')
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(ROOT, MUSIQUE), '-af', f'adelay={int(PAD_S * 1000)}:all=1',
                        '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', out], check=True)
    return out


def rythme(D):
    """mesures : coupes/min, contacts/s (impacts notés), plus long plan, images blanches, trous entre répliques"""
    tl = D.kit['tl']
    cs = sorted(c['image'] for c in tl['coupes'])
    dur = D.N / FPS
    plans = [b - a for a, b in zip(cs, cs[1:] + [D.N])]
    reps = sorted(tl['repliques'], key=lambda r: r['image'])
    trous = [round((b['image'] - a['fin_image']) / FPS, 2) for a, b in zip(reps, reps[1:])]
    r = dict(duree_s=round(dur, 2), coupes=len(cs), coupes_par_min=round(len(cs) / dur * 60, 1),
             plan_moyen_s=round(sum(plans) / len(plans) / FPS, 2), plan_max_s=round(max(plans) / FPS, 2),
             contacts=len(tl['impacts']), contacts_par_s=round(len(tl['impacts']) / dur, 3),
             blancs=len(tl.get('blancs', [])), repliques=len(reps), trou_max_s=max(trous) if trous else 0,
             fin_main=tl.get('fin_main'))
    tl['rythme'] = r
    print('  rythme :', json.dumps(r, ensure_ascii=False))
    return r


def build_final():
    D = build()
    n = D.kit['tl']['refermee'] + 74                     # la scène s'arrête quand la petite feuille pliée a disparu
    D = build(n)
    rythme(D)
    return D


if __name__ == '__main__':
    kit.run(build_final, NOM, fondu=(6, 0), titre='scène 10 « Le plan »')
