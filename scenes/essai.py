"""SCÈNE D'ESSAI « Frappez-moi » (fin de la scène 6) — 25 plans de story/scene_essai.md, 56 s.

  python3 -I scenes/essai.py            construit out/essai/essai.pk, mixe le son, rend out/essai/essai.mp4
  python3 -I scenes/essai.py build      construction + timeline seulement (rapide)
  python3 -I scenes/essai.py mix        construction + mixage (out/essai/essai_mix.wav)
  python3 -I scenes/essai.py son        construction + mixage + re-multiplexage de essai.mp4 SANS re-rendre l'image
                                        (refusé si les images ne sont plus celles de essai_video.mp4)
  python3 -I scenes/essai.py png 306 750 …   images de contrôle pleine taille (out/essai/controle/)

Une scène = du code : le Director simule le film image par image, chaque image est une fonction de sa liste
d'affichage. Musique : « Space Boss Battle Theme (Orbital Colossus) », Matthew Pablo (CC-BY 3.0), un seul passage
continu du morceau, décalé de MO secondes pour que :
  - la relance (début de la mesure 17 du morceau, 23,457 s) tombe sur la coupe du plan 11 (image 536) ;
  - les impacts des plans 6, 13, 15, 20 tombent sur des accents mesurés (carte : out/essai/orbital_colossus.beats.json) ;
  - la coupe au noir du plan 25 tombe sur l'accent de 60,604 s du morceau (image 1650 = 55,000 s).
Sons : uniquement des fichiers de assets/sfx/*/ listés dans un catalog.json + petites voix du pack.
"""
import os, sys, json, math, subprocess, pickle
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine.director import Director, FPS, ease
from engine.moves import Stage
from engine.camera import Cam
from engine.gfx import W, H, hexc
from engine import decor_ecole as de, paths, sprites, ui

OUT = os.path.join(paths.OUT, 'essai')
WORK = os.path.join(ROOT, 'work', 'essai')
MUSIC = os.path.join(ROOT, 'assets', 'music', 'libres', '05_bataille_epique', 'orbital_colossus_space_boss_battle.mp3')
N = 1680                      # 56 s : 55 s d'images + 1 s de carton
F_NOIR = 1650                 # coupe au noir (accent de la musique)
# --- carte des temps du morceau (mesurée : out/essai/orbital_colossus.beats.json) ---
BPM = 163.98
PER = 60.0 / BPM              # 0,3659 s
PH = 0.040                    # premier temps (s) ; temps forts (1er temps de la mesure) = temps k ≡ 0 (mod 4)
MO = 5.604                    # début du passage utilisé (s dans le morceau) : image f <-> morceau MO + f/30


def tf(track_s):
    """seconde du morceau -> image du film"""
    return (track_s - MO) * FPS


# ------------------------------------------------------------------------------------------- découpage
# (n°, image de début, image de fin, valeur, décor, résumé caméra) — n° = plan du découpage (story/scene_essai.md) ;
# les coupes internes (9a/9b, 12a/12b, 13a-c, 15a-c, 20a-d, 25a-d) sont notées dans TL['coupes'].
PLANS = [
    (1, 0, 90, 'PL -> PM de groupe', 'cour', "travelling de la bande (préau, à gauche) jusqu'à Metallix, légère avancée ; persos étagés en profondeur"),
    (2, 90, 150, 'TGP', 'cour', 'avancée lente (+3 %)'),
    (3, 150, 210, 'GP', 'cour', 'fixe, petit recul (-2 %), Erzo au tiers gauche'),
    (4, 210, 252, 'Insert scanner', 'cour', 'zoom numérique en deux paliers ; la fiche en haut à gauche'),
    (5, 252, 302, 'PM', 'cour', 'travelling latéral rapide gauche -> droite avec Erzo'),
    (6, 302, 327, 'PR de profil', 'cour', "fixe, zoom brusque +12 % sur l'impact, relâche, lente poussée (le poing tient 14 images)"),
    (7, 327, 375, 'Insert TGP torse (couleurs)', 'cour', "TGP du noyau éteint, le gant d'Erzo au bord ; poussée lente ; l'image saute 3 fois"),
    (8, 375, 403, 'PM à deux', 'cour', 'fixe, Metallix avance d\'un demi-pas, revers ; fouetté qui démarre en 2 images et suit Erzo'),
    (9, 403, 469, 'PE plongée qui suit, puis PM', 'plongee puis cour', "9a depuis la tour : la trajectoire d'Erzo passe loin devant Evan, qui se baisse puis se tourne vers lui ; 9b PM (autre axe) sur le pilier qui plie, Evan au fond le désigne"),
    (10, 469, 536, 'GP', 'cour', 'lente poussée, Erzo au tiers droit, la feuille se pose sur sa tête'),
    (11, 536, 596, 'TGP', 'cour', 'avancée rapide (+6 %), Evan au tiers gauche, la cour claire derrière le sous-titre'),
    (12, 596, 634, 'TGP puis PM', 'cour', '12a TGP des chaussures ; 12b PM au ras du sol qui court avec lui (il passe devant Luna et Ashura, au fond)'),
    (13, 634, 670, 'PM ras du gravier, GP, TGP', 'cour', "trois coups, trois plans : glissade latérale au ras du gravier ; coupe x2 aux 2e et 3e contacts (image blanche APRÈS le 3e contact)"),
    (14, 670, 711, 'PM (plan continu 14 + 15a)', 'cour', "il retombe accroupi ; Metallix se redresse en garde ; respiration (poussée +0,2 %/image, poussière qui retombe, « ting » dans l'œil)"),
    (15, 711, 810, 'PM, PM, PR', 'cour puis tour', '15a (suite du 14) la caméra monte avec le saut, pousse sur le viseur, suit la glissade ; 15b raccord au pied de la tour ; 15c PR, Metallix enfoncé dans le mur'),
    (16, 810, 868, 'GP', 'cour', 'petit zoom avant, Darky au tiers gauche (sous le préau, comme dans les plans larges)'),
    (17, 868, 924, 'TGP', 'tour', "torse de face : le noyau s'allume, puis il relève la tête et ses yeux s'allument"),
    (18, 924, 964, 'GP', 'tour', 'fixe, Evan au tiers gauche'),
    (19, 964, 1086, 'Écran partagé', 'tour', 'chaque case suit son perso en PM, inserts des yeux, les cases glissent, la diagonale se brise au croisement'),
    (20, 1086, 1194, 'PM, GP, TGP, PM -> PE', 'cour', "combo (11 images d'écart) caméra à l'épaule, Evan repoussé à chaque coup, coupes x2 aux contacts, recul sur la projection ; Metallix s'élève en vol stationnaire"),
    (21, 1194, 1254, 'PE de groupe en plongée', 'plongee', 'descente lente depuis la même hauteur ; la bande étagée en profondeur ; Metallix se pose à DROITE d\'Evan (ombre ronde qui grandit)'),
    (22, 1254, 1338, 'GP contre-plongée', 'cour', 'caméra sous le noyau, horizon sous le cadre, poussée +9 %, le noyau pulse'),
    (23, 1338, 1424, 'PM puis GP', 'facade', "12 images sur la fenêtre brisée et « #général », puis GP d'Ink à la réplique (bords de la fenêtre et éclats en amorce)"),
    (24, 1424, 1512, 'TGP', 'cour', 'poussée + translation latérale, feuilles au premier plan ; Evan ramassé tête basse au tiers gauche, tourné vers Metallix'),
    (25, 1512, 1650, 'PE, GP, PM à deux, PM amorce -> TGP', 'cour', "la lance sort de la main (GP), il la pointe sur Evan ; par-dessus l'épaule d'Evan, il fonce sur lui, lance en main, ses yeux remplissent l'écran"),
    (26, 1650, 1680, 'Carton', 'noir', "« LE GRAND RAID — scène d'essai »"),
]
P0 = {p[0]: p[1] for p in PLANS}

# ------------------------------------------------------------------------------------------- PLAN-MASQUE (géographie)
# La cour vue depuis l'entrée (x vers la droite, d = profondeur vers la tour de l'horloge, au fond au centre).
#
#   d (fond)                         tour de l'horloge (d 1340)
#    160 |                          Luna à terre (-15)
#     80 |              Evan (-125) [plans 1-10, en retrait]
#     70 |   Darky debout (-290, sous le préau)
#     40 |       Ashura à terre (-250, sous le préau)
#      0 |  pilier P1 (-200) | Erzo (-72) -> écrasé contre P1 (-187)    cratère, Metallix (45)
#        +------ préau (x < -188) ----+------------- cour -------------------------------------->  x
#   caméra (d < 0) : premier plan flou (pupitres, livres)
#
# Combat : Erzo, DEVANT et à DROITE d'Evan dès le plan 1 (« Laisse, j'm'en occupe » : il passe devant lui), court vers la
# DROITE (5-6) sans croiser personne ; le revers l'envoie à GAUCHE contre P1 (8-9) : vu de la tour (9a, plongée), sa
# trajectoire passe loin DEVANT Evan (80 unités plus près de la caméra), qui se baisse puis se tourne vers lui ; Evan
# court vers la DROITE (12) en passant devant Luna/Ashura (au fond), frappe Metallix (13-15a, Metallix glisse vers la
# droite) ; pied de la tour (15b-19) ; retour dans la cour (20) : Metallix arrive par la DROITE, Evan est projeté vers la
# GAUCHE et finit assis vers x = -120, TOURNÉ VERS LA DROITE. Plans 21-25 : Metallix se pose à DROITE d'Evan (x ≈ -10),
# tourné vers la GAUCHE : Evan le regarde, la lance vise Evan, avec la bande (Erzo, Ashura, Darky, Luna) derrière lui.
X_MET = 45.0          # Metallix (petit cratère)
X_LUNA, D_LUNA = -15.0, 160.0     # au fond, ENTRE Erzo et Metallix : jamais cachée par Erzo au plan 1
X_ASH, D_ASH = -250.0, 40.0
X_DARKY, D_DARKY = -290.0, 70.0
X_ERZO = -72.0        # Erzo DEVANT et à DROITE d'Evan : sa course vers Metallix ne croise personne
X_EVAN, D_EVAN = -125.0, 80.0     # 53 unités à gauche d'Erzo (devant lui) : jamais caché au plan 1, loin du pilier en 9b
X_PIL = -200.0        # pilier P1 où Erzo s'écrase (sa trajectoire passe devant Evan, 80 unités plus au fond)
TOUR_MX = 30.0        # Metallix devant le pied de la tour (vue « tour »)
# étalonnage « crépuscule » : le décor seul (plus sombre, plus contrasté, ombres violettes, or dans les hautes lumières,
# bas de l'image assombri), puis une courbe légère sur toute l'image ; contour chaud des persos côté soleil couchant
# (tour 2b : gravier plus sombre et plus saturé, moins de brume ; noirs à p2 ≈ 15, saturation médiane ≈ 136 au lieu de 105 ;
#  gain final x1,16 pour que les hautes lumières (fenêtres, gants, contours) montent vers p98 ≈ 200)
GRADE_BG = dict(sat=1.22, con=1.55, mul=(0.74, 0.71, 0.74), curve=0.5, pivot=0.5, shadows=(16, -2, 0), highlights=(-12, 14, 22),   # moins violet (retour du réalisateur)
                floor=(0.5, 0.72, (30, 8, 18)))
GRADE_POST = dict(sat=1.0, mul=(1.16, 1.16, 1.16), curve=0.45, pivot=0.5)
RIM_CHAUD = dict(color='#ffc070', amt=0.6, light=(0.45, 1.0), width=1, halo=0.16, keep_outline=True)   # le contour noir reste noir

TL = dict(plans=[], coupes=[], impacts=[], repliques=[], sons=[], musique={}, avertissements=[])
GEO = {}              # repères de construction pour les garde-fous (image où Erzo est au pilier…)
CAT_SFX = {}          # 'combat/coups/coup_poing_lourd_02' -> entrée de catalog.json


def load_sfx_catalogs():
    for dp, dn, fn in os.walk(paths.SFX):
        if '_raw' in dp: continue
        if 'catalog.json' in fn:
            try:
                items = json.load(open(os.path.join(dp, 'catalog.json'), encoding='utf-8'))
            except Exception:
                continue
            if not isinstance(items, list): continue
            for it in items:
                f = it.get('fichier')
                if f: CAT_SFX[os.path.splitext(f)[0]] = it


def build():
    """construit la scène (Director). PLAN-MASQUE (géographie gardée du début à la fin, détail au-dessus de X_MET) :
         fond (tour de l'horloge, d 1340)
           Luna à terre (x -15, d 160)        Darky debout sous le préau (x -290, d 70)    Ashura à terre (x -250, d 40)
           Evan (x -125, d 80, plans 1-10 : en retrait, à GAUCHE d'Erzo)
         préau à GAUCHE (piliers -200, -345…) | Erzo (-72) -> écrasé contre le pilier -200 (x -187) | cratère + Metallix (x 45)
         caméra (premier plan flou, d < 0)
       Erzo : vers la DROITE (5-6) sans croiser Evan, revers -> à GAUCHE contre le pilier (8-9), passe loin DEVANT Evan.
       Evan : vers la DROITE (12-15a). Plan 20 : Metallix arrive par la DROITE, Evan projeté vers la GAUCHE, assis vers x -122,
       TOURNÉ VERS LA DROITE. Plans 21-25 : Metallix se pose à DROITE d'Evan (x ≈ -12), tourné vers la GAUCHE : Evan le
       regarde ; la lance vise Evan, la bande (Erzo, Ashura, Darky, Luna) derrière lui."""
    load_sfx_catalogs()
    D = Director(N)
    S = Stage(D)
    cam = D.cam
    E = S.add('evan', x=X_EVAN, face=1)
    EA = S.add('evan_alt', x=X_EVAN, face=1, visible=False)
    K = S.add('erzo', x=X_ERZO, face=1)
    M = S.add('metallix', x=X_MET, face=-1)
    L = S.add('luna', x=X_LUNA, face=1)
    A = S.add('ashura', x=X_ASH, face=1)
    DK = S.add('darky', x=X_DARKY, face=1, visible=False)
    I = S.add('ink', x=2.0, face=1, visible=False)
    ALL = [E, EA, K, M, L, A, DK, I]
    M.z = 1
    E.d = D_EVAN; L.d = D_LUNA; A.d = D_ASH; DK.d = D_DARKY      # profondeur (moteur : Actor.d)

    # ------------------------------------------------------------------ outils
    def show(*acts):
        for a in ALL: a.visible = a in acts

    def now(gen, cat='act'):
        """lance une tâche dont la 1re étape s'exécute À CETTE IMAGE (D.go démarre une image plus tard)"""
        t = D.go(gen, cat)
        try:
            v = next(gen); t.wait = max(0, int(v or 1) - 1)
        except StopIteration:
            t.alive = False
        return t

    def freeze(n):
        """arrêt sur image de n images (persos et tâches 'act' gelés ; caméra, effets et le fil principal continuent)"""
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    dec = {'cour': [], 'tour': []}
    VIEW = ['cour']

    def set_view(vue, lum='crepuscule', **kw):
        D.bg = de.bg(vue, lum, **kw)
        D.bg['grade'] = (dict(GRADE_BG) if vue not in ('facade', 'plongee') else
                         dict(GRADE_BG, mul=(0.64, 0.60, 0.65), con=1.65, floor=(0.6, 0.5, (30, 8, 18))) if vue == 'facade' else   # mur ≈ 60 %
                         dict(GRADE_BG, mul=(0.68, 0.64, 0.68), floor=(0.45, 0.5, (34, 10, 22))))   # plongée : le gravier remplit l'image
        D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.65
        if vue == 'plongee': D.post['bloom_gain'] = 0.18                # vue d'en haut : la ligne de craie du terrain ne doit pas
        else: D.post.pop('bloom_gain', None)                            # « briller » comme un rayon derrière Erzo
        VIEW[0] = vue
        D.decals = tuple(dec['tour' if vue == 'tour' else ('cour' if vue in ('cour', 'plongee') else 'x')] if vue != 'facade' else ())

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if VIEW[0] == vue or (vue == 'cour' and VIEW[0] == 'plongee'): D.decals = tuple(dec[vue])

    IMP = [None]           # coup en cours (indice dans TL['impacts'], puissance) : ses sons sont mis au niveau de sa puissance

    def sfx(name, vol=1.0, f=None, at=None, pan=None, align=True, imp=False, tag=None, **kw):
        """bruitage réel (fichier listé dans un catalog.json) ; align : son transitoire (impact_s du catalogue) calé sur l'image f ;
        imp=True : couche du coup courant (niveau réglé au mixage d'après sa puissance) ; tag : traitement au mixage
        ('loin' : passe-bas 2 kHz ; 'sc' : grand whoosh qui fait aussi baisser la musique ; 'apres_noir' : passe la coupe au noir).
        Garde-fou : un son marqué « a_eviter » dans son catalogue (ton pur, sinus, carré…) est refusé."""
        if not os.path.splitext(name)[1] and name not in CAT_SFX and not name.startswith('voix/'):
            raise KeyError(f'son hors catalogue : {name}')
        if CAT_SFX.get(name, {}).get('a_eviter'):
            raise ValueError(f'son à éviter : {name} ({CAT_SFX[name]["a_eviter"]})')
        f = D.f if f is None else f
        off = 0.0
        e = CAT_SFX.get(name)
        if align and e and e.get('impact_s'): off = float(e['impact_s']) * FPS
        ev = D.sfx(name, vol, at=at, pan=pan, delay=(f - D.f) - off, **kw)
        if imp and IMP[0] is not None: ev['imp'] = IMP[0]
        if tag: ev['tag'] = tag
        return ev

    def sub(who, text, voice, pos='bas', dur=None, f_end=None, delay=0, **kw):
        d = dur or S.reading_time(text)
        if f_end is not None: d = min(d, f_end - (D.f + delay))
        u = S.sub(who, text, d, pos=pos, voice=voice, delay=delay, **kw)
        TL['repliques'].append(dict(image=D.f + delay, temps_s=round((D.f + delay) / FPS, 3), perso=who, texte=text, voix=voice,
                                    duree_images=d, duree_lecture_images=S.reading_time(text), position=pos,
                                    x=kw.get('x'), largeur_max=kw.get('maxw')))
        return u

    def contact_x(Att, Vic, mv, y=None):
        """x où placer Att pour que l'image d'impact de mv touche Vic au pixel (recouvrement 3 unités)"""
        if y is not None: Att.y = y
        Att.look(Vic)
        m = S.move_def(Att, mv)
        tx, hx, hy, reach = S.contact_point(Att, Vic, m)
        return tx

    def contact(Att, Vic, mv, power, scheme, ang=None, label=None, fx=True):
        """À CETTE IMAGE : l'image d'impact de mv est affichée, on vérifie le contact au pixel, on pose les effets."""
        m = S.move_def(Att, mv)
        an = Att.sh.anim(m['anim'])
        Att.t = float(m['contact']); Att._set()
        lr, lh = Att.sh.lead_point(Att.gk, Att.faces, Att.air)
        hx = Att.x + Att.face * (lr - 1.0); hy = Att.y + lh
        n = S.contact_px(Att, an['frames'][m['contact']], an['faces'], Att.air, Vic)
        if n > 15:
            msg = (f'[garde-fou contact] image {D.f}: {Att.char}.{mv} recouvre {Vic.char} de {n} px (> 15 : les corps se '
                   f'rentrent dedans au lieu de se toucher)')
            print('  ' + msg); TL['avertissements'].append(msg)
        if n == 0:
            fv = Vic.sh.frame(Vic.gk, Vic.faces, Vic.air)
            msg = (f'[garde-fou contact] image {D.f}: {Att.char}.{mv} ne touche pas {Vic.char} '
                   f'(att x={Att.x:.1f} y={Att.y:.1f} face={Att.face} lead=({lr:.1f},{lh:.1f}) ; vic x={Vic.x:.1f} y={Vic.y:.1f} gk={Vic.gk} '
                   f'w={fv.w * Vic.sh.scale:.1f} ax={fv.ax * Vic.sh.scale:.1f})')
            print('  ' + msg); TL['avertissements'].append(msg)
        if ang is None: ang = 0 if Att.face > 0 else 180
        if fx: hitfx(Vic, hx, hy, power, scheme, ang)
        IMP[0] = (len(TL['impacts']), power)
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(MO + D.f / FPS, 3),
                                  attaquant=Att.char, cible=Vic.char, entree_catalogue=f'{Att.char}.{m["anim"]}',
                                  image_planche=Att.gk, image_cible=Vic.gk, contact_px=int(n), puissance=power, plan=cur_plan[0],
                                  sous_plan=CUT[0], note=label or ''))
        D.mark(f'contact_{Att.char}_{mv}_{D.f}')
        return hx, hy

    def U():
        """unités monde par hauteur d'écran au zoom courant (les effets gardent la même taille À L'ÉCRAN dans tous les plans)"""
        return H / (cam.z * cam.zmul)

    def hitfx(Vic, hx, hy, power, scheme, ang):
        """effets d'un coup (analysis/ref_combat.md §2-§7) : étoile DERRIÈRE les deux persos (le membre qui frappe reste
        visible), étincelles dans le sens du coup, onde de choc, secousse et à-coup de zoom ; flash d'écran à l'image
        SUIVANTE (l'image de contact reste lisible)."""
        u = U()
        r = {1: 0.05, 2: 0.066, 3: 0.085, 4: 0.105}[power] * u
        D.fx('hit', 4 + power, 'under', x=hx, y=hy, r=r, scheme=scheme, ang=ang, n=11, streaks=4 + 3 * power)
        D.fx('sparks', 8 + 2 * power, 'over', x=hx, y=hy, n=5 + 4 * power, speed=(0.010 + 0.004 * power) * u, scheme=scheme,
             ang=ang, spread=60, g=0.0012 * u)
        if power >= 3:
            D.fx('ring', 7 + power, 'under', x=hx, y=hy, r0=0.02 * u, r1=(0.10 + 0.035 * power) * u, flat=1.0, width=2.0, alpha=0.75)
            D.fx('flash', 2, 'screen', delay=1 if power == 3 else 3, color=(255, 255, 255), alpha=0.22)
        if power >= 4:
            D.fx('hit', 8, 'under', delay=3, x=hx, y=hy, r=r * 1.5, scheme=scheme, ang=ang, n=9, streaks=10)
            D.fx('lines_r', 8, 'screen', delay=3, x=hx, y=hy, n=56, inner=0.34, alpha=0.65, fadeout=5)
        cam.shake({1: 10, 2: 20, 3: 36, 4: 60}[power], {1: 6, 2: 8, 3: 10, 4: 14}[power])
        cam.punch({1: 0.0, 2: 0.04, 3: 0.08, 4: 0.12}[power])
        Vic.jit = 0.6 + 0.5 * power

    def dust(x, y, kind='dust_m', **kw):
        """nuage pixel art à une taille d'écran raisonnable quel que soit le zoom"""
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, kind=kind, scale=sc, **kw)

    def nb_frames(x, y, ang=0.0, big=1.0, wide=None):
        """2 images d'impact noir et blanc juste APRÈS l'image de contact (silhouettes blanches + éclat dentelé, puis l'inverse).
        wide = (cx, cy, z, hc) : ces 2 images sont cadrées plus large (les deux silhouettes entières, lisibles), puis la
        caméra revient exactement au cadrage d'avant."""
        def g():
            yield 1
            back = None
            if wide is not None:
                back = (cam.cx, cam.cy, cam.z, cam.roll, cam.hc_base, cam.auto_hc, dict(cam.tw), cam.zmul, cam.mode, cam.offx, cam.offy)
                cam.cut(cx=wide[0], cy=wide[1], z=wide[2], hc=wide[3], roll=0.0, auto_hc=False)
                c = Cam(wide[0], wide[1], wide[2], 0.0, wide[3])
            else:
                c = Cam(*cam.tup())
            sx, sy = c.w2s(x, y)
            d = math.cos(math.radians(ang))
            D.impact(1, bg='#000000', fg='#ffffff',
                     under=[('jag', 2, dict(sx=sx + d * 90, sy=sy, r=430 * big, n=13, rin=0.22, color=(255, 255, 255), ax=1.35, ay=0.8, rot=0.3))])
            yield 1
            D.impact(1, bg='#ffffff', fg='#000000',
                     under=[('jag', 2, dict(sx=sx + d * 60, sy=sy, r=300 * big, n=17, rin=0.5, color=(0, 0, 0), ax=1.2, ay=0.85))],
                     over=[('lines_r', 2, dict(sx=sx, sy=sy, n=64, inner=0.2, alpha=1.0, color=(0, 0, 0), thick=1.3))])
            yield 1
            if back is not None:
                cam.cx, cam.cy, cam.z, cam.roll, cam.hc_base, cam.auto_hc, tw, cam.zmul, cam.mode, cam.offx, cam.offy = back
                cam.tw.clear(); cam.tw.update(tw); cam.cut_now = True
        now(g(), 'fx')

    def white(n=1, delay=0):
        """image blanche plein écran (coupe x2 sur un coup lourd, ref_combat §4.3) ; les sous-titres restent par-dessus ;
        delay=1 : l'image de contact reste visible, le blanc tombe sur l'image suivante"""
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    # teinte du coup reçu : JAMAIS un aplat rouge (on confondrait avec Erzo) : flash blanc d'une image puis un léger voile
    # rouge TRANSPARENT qui garde les couleurs du sprite (mul + add = mélange de 30 % / 15 % vers le rouge), et c'est tout
    TINT = {'W': dict(sil=(247, 253, 253)),
            'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 48)),
            'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26))}

    def tint(V, seq='qWrq'):
        """cycle de teinte de la victime : q voile rouge 15 % À L'IMAGE DE CONTACT (le contact reste lisible), W flash blanc
        (1 image), r voile rouge 30 %, q 15 %"""
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        now(g(), 'fx')

    def path(a, pts, e='lin'):
        """déplacement le long d'une liste [(image, x, y)] (interpolation, courbe e par segment)"""
        def g():
            for (f0, x0, y0), (f1, x1, y1) in zip(pts[:-1], pts[1:]):
                n = max(1, int(f1 - f0))
                for i in range(1, n + 1):
                    u = ease(i / n, e)
                    a.x = x0 + (x1 - x0) * u; a.y = y0 + (y1 - y0) * u
                    yield 1
        return now(g())

    def arc_path(a, f0, f1, p0, p1, h, e='lin'):
        def g():
            n = max(1, f1 - f0)
            for i in range(1, n + 1):
                u = ease(i / n, e)
                a.x = p0[0] + (p1[0] - p0[0]) * u
                a.y = p0[1] + (p1[1] - p0[1]) * u + h * 4 * u * (1 - u)
                yield 1
        return now(g())

    def fall(a, f0, f1, p0, p1):
        """chute balistique (gravité : lente en haut, rapide en bas) de p0 à p1 entre les images f0 et f1"""
        def g():
            n = max(1, f1 - f0)
            for i in range(1, n + 1):
                u = i / n
                a.x = p0[0] + (p1[0] - p0[0]) * u
                a.y = p0[1] + (p1[1] - p0[1]) * u * u
                yield 1
        return now(g())

    def frames_at(a, anim, keys, air=None):
        """joue les images d'une animation du catalogue UNE fois, à des images du film choisies : keys = [(image, index)].
        Garde-fou : refuse une image « à éviter » du catalogue (tête en bas…)."""
        an = a.sh.anim(anim)
        for (_, k) in keys:
            gk = an['frames'][k]
            if gk in a.sh.cat.avoid:
                raise ValueError(f'frames_at : {a.char}.{anim}[{k}] = {gk} est « à éviter » ({a.sh.cat.avoid[gk]})')

        def g():
            a.play(anim, fps=0, loop='once', air=air)
            last = D.f
            for (f, k) in keys:
                if f > last: yield f - last
                last = f
                if D.f > f + 1: continue                 # clé en retard (arrêt sur image entre-temps) : on ne revient pas en arrière
                a.t = float(k); a._set()
            yield 1
        old_t = getattr(a, '_fa_task', None)
        if old_t is not None: old_t.alive = False       # une nouvelle série d'images remplace la précédente
        a._fa_task = now(g())
        return a._fa_task

    def emitter(dur, every, fn):
        def g():
            for i in range(dur):
                if i % every == 0: fn(i)
                yield 1
        return now(g(), 'fx')

    def handheld(dur, amp=5.0, seed=3):
        """caméra à l'épaule : dérive continue de ±amp px écran à 2-3 Hz (moteur : cam.jx / cam.jy), sous les tremblements
        d'impact ; ne touche ni au cadrage ni au suivi"""
        r = np.random.default_rng(seed)
        ph = r.random(6) * 6.28

        def g():
            for i in range(dur):
                t = i / FPS
                cam.jx = amp * (0.65 * math.sin(2 * math.pi * 2.2 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 3.1 * t + ph[1]))
                cam.jy = amp * 0.6 * (0.6 * math.sin(2 * math.pi * 1.9 * t + ph[2]) + 0.4 * math.sin(2 * math.pi * 2.9 * t + ph[3]))
                yield 1
            cam.jx = cam.jy = 0.0
        return now(g(), 'fx')

    def bbox(a):
        """boîte monde (x0, x1, y0, y1) de l'image affichée de a (échelle de la planche et sx/sy compris)"""
        fr = a.sh.frame(a.gk, a.faces, a.air)
        k = a.sh.scale
        xs = sorted([a.x + a.face * (0 - fr.ax) * k * a.sx, a.x + a.face * (fr.w - fr.ax) * k * a.sx])
        return xs[0], xs[1], a.y + (fr.ay - fr.h) * k * a.sy, a.y + fr.ay * k * a.sy

    def on_screen(a, margin=0.0):
        """a est-il (en partie) dans le cadre de la caméra principale ?"""
        c = Cam(*cam.tup())
        x0, x1, y0, y1 = bbox(a)
        pts = [c.w2s(x0, y0), c.w2s(x1, y1)]
        sx0, sx1 = min(p[0] for p in pts), max(p[0] for p in pts)
        sy0, sy1 = min(p[1] for p in pts), max(p[1] for p in pts)
        return sx1 > -margin and sx0 < W + margin and sy1 > -margin and sy0 < H + margin

    def frame_on(a, z, sx=0.5, eye=0.33, eye_k=0.78):
        """cadrage d'un gros plan : le perso au x écran `sx` (0..1, 0,36 = tiers gauche), ses yeux (eye_k de sa hauteur)
        à la hauteur écran `eye` (0,33 = tiers haut) -> (cx, cy)"""
        x0, x1, y0, y1 = bbox(a)
        ey = y0 + (y1 - y0) * eye_k
        return a.x - (sx - 0.5) * W / z, ey - (0.5 - eye) * H / z

    CUT = ['']

    def cut(label, val, cx, cy, z, hc=None, roll=0.0, auto_hc=False, keep=()):
        """COUPE franche : caméra + fin des effets posés dans le monde au plan précédent (sinon ils réapparaissent à une
        autre échelle : les nuages agrandis 14 fois du plan 2) + note dans la timeline"""
        for e in D.fxs:
            if e in keep or e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in ALL: a.trail_n = 0
        cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=auto_hc)
        CUT[0] = label
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=cur_plan[0], sous_plan=label, valeur=val, z=round(z, 2)))

    cur_plan = [0]

    def plan(n):
        """attend le début du plan n et le note dans la timeline"""
        p = next(q for q in PLANS if q[0] == n)
        yield from D.until(frame=p[1])
        cur_plan[0] = n
        TL['plans'].append(dict(plan=n, debut=p[1], fin=p[2], debut_s=round(p[1] / FPS, 3), fin_s=round(p[2] / FPS, 3),
                                duree_s=round((p[2] - p[1]) / FPS, 3), valeur=p[3], decor=p[4], camera=p[5]))
        cam.offx = cam.offy = 0.0; cam.roll = 0.0; cam.jx = cam.jy = 0.0
        D.post.pop('hud', None)

    def smoke_column(x, y, dur, every=7, kind='smoke_m', scale=0.7, vy=0.35):
        return emitter(dur, every, lambda i: D.fx('puff', 34, 'under', x=x + (i % 3 - 1) * 3, y=y, kind=kind, scale=scale, vx=0.12, vy=vy, alpha=0.45, flip=(i // every) % 2 == 0))

    S.rim(M, '#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
    for a_ in (E, EA, K, L, A, DK, I):                                  # contour chaud côté soleil couchant (les persos claquent)
        S.rim(a_, **RIM_CHAUD)
    # coups utilisés (entrées du catalogue, image d'impact = « impact » du catalogue) ; recouvrement visé : 3 unités
    for a_, mv in ((M, 'revers_de_main_de_face'), (E, 'coup_de_pied_haut'), (E, 'glissade_tacle'), (E, 'homing_attack'), (K, 'grand_direct')):
        S.define_move(a_, mv, overlap=3.0)
    for mv in ('coup_de_genou', 'direct_en_fente', 'second_direct'):
        S.define_move(M, mv, overlap=3.0)
    # 3e coup de la rafale : r13_22 (la jambe monte jusqu'au VISAGE d'un Metallix redressé, bras le long du corps : rien ne
    # s'interpose ; en garde r4_6, ses poings levés devant le visage prendraient le coup à sa place)
    S.define_move(E, 'coup_de_pied_visage', anim='coup_de_pied_haut', contact=3, fps=15, overlap=3.0)
    # glissade : le contact est r9_16 (pieds tendus, chaussure sur le tibia) ; le nuage de r9_17 jaillit APRÈS, à l'impact
    S.define_move(E, 'glissade_tacle', anim='glissade_tacle', contact=2, fps=15, overlap=3.0)
    SUBR = dict(x=1300, maxw=1040)
    LIGHT = (232, 216, 226)       # lavande pâle (BGR) : le fond clair et pastel de ses vidéos, sous un texte foncé à contour noir

    def place_contact(Att, Vic, mv, lo=3, y=None, far=90.0, side=None):
        """x où placer Att pour que l'image d'impact de mv touche Vic AU PIXEL, mesuré sur les images réellement affichées
        (celle de Vic à l'impact) : on avance de loin par pas de 0,25 unité jusqu'au premier recouvrement >= lo px.
        side = +1 : Att frappe depuis la DROITE de Vic, -1 depuis la gauche (défaut : le côté où il est)"""
        if y is not None: Att.y = y
        if side is None: side = 1 if Att.x >= Vic.x else -1
        Att.face = -side
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); gk = an['frames'][m['contact']]
        air = Att.air if an.get('ancre') is None else an.get('ancre') == 'centre'
        x0 = Att.x; side = -Att.face; best = None
        for k in range(int(far * 4)):
            Att.x = Vic.x + side * (far - k * 0.25)
            if S.contact_px(Att, gk, an['faces'], air, Vic) >= lo:
                best = Att.x; break
        Att.x = x0
        return best if best is not None else Vic.x + side * 10.0

    def gap_px(Att, Vic):
        """recouvrement (px monde) des images affichées de Att et Vic (0 = ils ne se touchent pas)"""
        return S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic)

    def keep_clear(mover, other, n, step=0.5):
        """pendant les n images qui suivent (tâche lancée APRÈS les déplacements de ces images), recule `mover` à l'opposé de
        `other` tant que leurs images affichées se recouvrent : le premier contact est l'image d'impact, jamais avant"""
        def g():
            for _ in range(n):
                side = 1 if mover.x >= other.x else -1
                k = 0
                while gap_px(mover, other) > 0 and k < 120:
                    mover.x += side * step; k += 1
                yield 1
        return D.go(g())

    def head_point(a):
        """(x, y) monde du haut de la tête de l'image affichée (moyenne des colonnes du 1/5 supérieur du sprite)"""
        fr = a.sh.frame(a.gk, a.faces, a.air); m = fr.rgba[..., 3] > 0; k = a.sh.scale
        ys, xs = np.where(m)
        top = ys.min(); sel = ys <= top + max(2, (ys.max() - top) // 5)
        hx = (xs[sel].mean() + 0.5 - fr.ax) * k
        return a.x + a.face * hx, a.y + (fr.ay - top) * k

    def eye_of(a, dark=False):
        """(x, y) monde de l'œil de l'image affichée : pixels jaunes/dorés ou verts du haut du sprite ; dark=True : les
        pupilles (pixels presque noirs du haut de la tête, hors contour)"""
        fr = a.sh.frame(a.gk, a.faces, a.air); px = fr.rgba.astype(int); k = a.sh.scale
        al = px[..., 3] > 0
        ys0 = np.where(al)[0]; top, bot = ys0.min(), ys0.max()
        band = np.zeros_like(al); band[top + int((bot - top) * 0.12):top + max(3, int((bot - top) * 0.45))] = True
        if dark:
            m = al & band & (px[..., 0] < 60) & (px[..., 1] < 60) & (px[..., 2] < 60)
        else:
            m = al & band & (((px[..., 0] > 170) & (px[..., 1] > 140) & (px[..., 2] < 110)) |
                             ((px[..., 1] > 120) & (px[..., 1] > px[..., 0] + 40) & (px[..., 1] > px[..., 2] + 40)))
        ys, xs = np.where(m)
        if len(xs) == 0:
            hx_, hy_ = head_point(a); return hx_, hy_ - 6.0
        return a.x + a.face * (xs.mean() + 0.5 - fr.ax) * k, a.y + (fr.ay - ys.mean() - 0.5) * k

    def leaf_drift(e):
        """décalage en x (monde) de l'endroit où se pose la feuille de l'effet ecole_feuilles e (n = 1) par rapport à p['x'] :
        même tirage que decor_ecole.fx_feuilles"""
        from engine.gfx import rng as _rng
        p = e['p']; r = _rng(e['seed'])
        ex, ey, ed = p.get('etendue', (40.0, 25.0, 60.0))
        x0 = (r.random() - 0.5) * ex; y0 = p['y'] + r.random() * ey; r.random()
        a = r.random() * 2 * math.pi; sp = p['souffle'] * (0.4 + 0.8 * r.random())
        vx, vy = math.cos(a) * sp, abs(math.sin(a)) * sp * 1.1 + 0.6; r.random()
        T = 10.0 + 8 * r.random(); fl = 2.0 + 3.0 * r.random(); w_ = 0.10 + 0.08 * r.random(); ph = r.random() * 6.28
        kc = 0.7 + 0.6 * r.random()

        def at_t(t):
            tau = T * (1 - math.exp(-t / T))
            return (x0 + vx * tau + p['vent'] * t + math.sin(w_ * t + ph) * fl,
                    y0 + vy * tau - p['chute'] * t * kc - abs(math.cos(w_ * t * 0.5 + ph)) * fl * 0.4)
        for k in range(600):
            if at_t(float(k))[1] <= p['sol']: return at_t(float(k))[0]
        return 0.0

    # ================================================================== LE FILM
    def main():
        # -------------------------------------------------------------- 1. PL -> PM de groupe : la cour au crépuscule (travelling)
        yield from plan(1)
        set_view('cour')
        decal('cour', 'crater', X_MET, 0, 24)
        decal('cour', 'dirt', X_LUNA + 6, D_LUNA, 18)                        # gravier labouré sous Luna (sa propre tornade)
        show(E, K, M, L, A, DK)
        M.pose('tete_vers_camera'); M.face = -1; M.x = X_MET
        L.pose('a_plat_ventre', k=2); L.face = -1; L.x = X_LUNA              # à terre au fond, joue au sol, œil ouvert
        A.pose('a_terre_sur_le_dos'); A.face = 1; A.x = X_ASH                 # sur le dos sous le préau (tête à gauche)
        DK.pose('poings_leves_dents_serrees'); DK.face = 1; DK.x = X_DARKY     # sous le préau : il regarde le combat
        K.pose('neutre_garde_profil'); K.face = 1; K.x = X_ERZO
        E.pose('neutre_profil'); E.face = 1; E.x = X_EVAN; E.d = D_EVAN
        for a in ALL: a.noblur = True                                    # travelling : les persos immobiles restent nets
        z1 = 6.2
        cut('1', 'PL -> PM groupe', -205, cam.cyg(z1) + 3, z1, hc=30)
        cam.to(82, 'io', cx=X_MET - 28, z=6.7, cy=cam.cyg(6.7) + 1)       # de la bande (préau) jusqu'à Metallix ; légère avancée
        de.premier_plan(D, 90, 'cour', 'crepuscule', objets=[('pupitre', 0.07, 0.62, False, 1.07), ('pile', 2.75, 0.6, False, 1.08)])
        S.members(8, dur=90)
        smoke_column(X_MET + 2, 3, 90, every=6, kind='smoke_l', scale=0.75, vy=0.55)          # vraie colonne derrière Metallix
        emitter(88, 9, lambda i: D.fx('puff', 30, 'under', x=X_LUNA + 6 + (i % 3) * 3, y=2, d=D_LUNA, kind='smoke_m', scale=0.45,
                                      vx=0.1, vy=0.3, alpha=0.45))                         # Luna fume encore (au fond)
        D.fx('motes', 90, 'over', kind='ember', n=30, wind=(1.5, -0.6), alpha=0.9, fadein=1, fadeout=8)
        sfx('ambiance/vent/vent_parc_01', 0.55, dur=25.0, fi=0.4, fo=1.5)
        sfx('ambiance/vent/vent_foret_01', 0.4, f=690, dur=25.0, fi=1.5, fo=1.5)
        sfx('ambiance/vent/vent_parc_01', 0.5, f=1420, start=3.0, dur=7.5, fi=1.5, fo=0.3)
        sfx('puissance/feu/crepitement_06', 0.9, dur=7.0, fi=0.3, fo=2.0, pan=-0.2)   # braises qui claquent (vers celles de Luna)
        sfx('combat/metal/metal_cliquetis_01', 0.22, f=50, at=X_MET)
        sfx('combat/metal/metal_cliquetis_03', 0.18, f=72, at=X_MET)
        yield 82
        cam.to(8, 'lin', z=6.75)

        # -------------------------------------------------------------- 2. TGP Metallix « Suivant. »
        yield from plan(2)
        for a in ALL: a.noblur = False
        show(E, K, M, L, A, DK)
        cx2, cy2 = M.sh.core_point(M.gk, M.faces, M.air)
        cut('2', 'TGP', M.x + M.face * cx2 * 0.6, M.y + 26.5, 38.0, hc=14)
        cam.to(60, 'lin', z=39.1)
        D.fx('motes', 60, 'over', kind='ember', n=10, wind=(1.2, -0.5), alpha=0.8, fadein=1, fadeout=8)
        S.core_pulse(M, n=1, period=40, peak=0.75, base=0.22)
        S.eyes(M, amt=0.65, dur=10)
        sfx('puissance/electricite/decharge_tesla_02', 0.35, f=P0[2] + 3, at=M)   # grésillement court (étincelles réelles, pas un sifflement)
        yield 6
        sub('metallix', 'Suivant.', 'assets/sfx/voix/metallix/metallix_grave_01.wav', f_end=P0[3])

        # -------------------------------------------------------------- 3. GP Erzo « Laisse, j'm'en occupe. »
        yield from plan(3)
        K.pose('neutre_garde_profil'); K.face = 1
        S.rim(K, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        cx3, cy3 = frame_on(K, 36.0, sx=0.30, eye=0.30)               # yeux au tiers haut : les gants restent AU-DESSUS du texte
        cut('3', 'GP', cx3, cy3, 36.0, hc=20)
        cam.to(60, 'lin', z=35.3)
        D.fx('motes', 60, 'over', kind='ember', n=8, wind=(1.2, -0.5), alpha=0.7, fadein=1, fadeout=8)
        K.play('poings_entrechoques', fps=12, loop='once')            # joué une seule fois, AVANT la réplique ; contact = image 2
        yield 5
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        D.fx('sparks', 9, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, n=12, speed=0.03 * U(), scheme='white', spread=200, g=0.002 * U())
        D.fx('hit', 4, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, r=0.05 * U(), scheme='white', streaks=6)
        sfx('combat/coups/claque_legere_02', 0.75, at=K)
        yield 3
        sub('erzo', "Laisse, j'm'en occupe.", 'voix/erzo_1', f_end=P0[4], x=1390, maxw=940)

        # -------------------------------------------------------------- 4. insert scanner : verrouillage sur Erzo (vue de Metallix)
        yield from plan(4)
        S.rim(K, '#ffe8e0', amt=0.95, light=None, width=1, halo=0.7)     # contour clair : la cible reste lisible en rouge
        M.visible = False                                               # c'est SON regard : il n'est pas dans l'image
        S.core(M, 0.18, dur=4)
        K.pose('neutre_garde_profil')
        K.noblur = True; K.white = 0.22                                  # la cible reste NETTE et CLAIRE dans la vue scanner (rouge sur rouge sinon)
        z0 = 7.0
        cut('4', 'insert scanner', K.x - 30, cam.cyg(z0) + 8, z0, hc=36, auto_hc=True)   # Erzo à droite du centre : le cadre glisse vers le bord droit, loin d'Evan
        roles = [('evan', ''), ('ink', ''), ('ashura', 'copie'), ('luna', 'copie'), ('erzo', 'cible'), ('hanane', ''), ('sasaki', ''), ('darky', '')]
        S.scan(42, target=K, lock_at=9, roles=roles, roles_label='COPIES 2/8', roles_size=96,
               card=dict(threat='MENACE : NÉGLIGEABLE', t0=20, x=W * 0.035, y=H * 0.255), max_s=2.0)   # fiche sur une zone vide
        # sons du verrouillage calés sur la recette de ui._lock / ui._card : petit cadre 219-220, grand cadre 224, fiche 230,
        # « MENACE : NÉGLIGEABLE » tapée de 234 à 244 (2 caractères par image). Aucun bip : que de vrais sons texturés.
        sfx('tech/glitch/interference_hf_04', 0.40, f=P0[4], start=0.2, dur=1.4, fi=0.05, fo=0.25)   # texture du scanner (craquements, souffle)
        sfx('puissance/vent/souffle_bref_02', 0.30, f=P0[4] + 1)
        sfx('tech/servos/servo_petit_20deg', 0.35, f=P0[4] + 9, dur=0.2, fo=0.05)    # 219 : la visée fait le point (servo)
        sfx('puissance/electricite/disjoncteur_01', 0.40, f=P0[4] + 9)              # 219 : verrouillage (claquement électromécanique)
        sfx('puissance/electricite/decharge_tesla_01', 0.30, f=P0[4] + 14)          # 224 : le grand cadre claque
        sfx('tech/bips/gache_electrique_01', 0.28, f=P0[4] + 20, dur=0.3, fo=0.1)   # 230 : la fiche (bourdonnement électrique)
        sfx('tech/clavier/clavier_rapide_04', 0.22, f=P0[4] + 24, start=0.30, dur=0.36, fi=0.01, fo=0.06)   # 234-244 : la ligne tapée
        yield 8
        # Erzo démarre sa course (court_vite) et ne s'arrête qu'au contact (plan 6)
        K.play('court_vite', fps=16, loop='loop')
        xc6 = contact_x(K, M, 'grand_direct')
        K.y = 0.0
        D.go(D.move(K, x=xc6 - 5, dur=P0[6] - D.f - 1, e='in'))
        yield 6
        cam.to(3, 'out', z=z0 * 1.3, cx=K.x - 16, cy=cam.cyg(z0 * 1.3) + 7)          # palier 1
        yield 14
        cam.to(3, 'out', z=z0 * 1.6, cx=K.x - 10, cy=cam.cyg(z0 * 1.6) + 6)          # palier 2 (z ≈ 11 : Erzo net et grand)

        # -------------------------------------------------------------- 5. PM : Erzo court, la fiche (déjà remplie) claque en rouge sur lui
        yield from plan(5)
        S.rim(K, **RIM_CHAUD)
        K.noblur = False; K.white = 0.0
        M.visible = True
        z5 = 11.0
        cut('5', 'PM', K.x + 30, cam.cyg(z5) + 6, z5, hc=30, auto_hc=True)
        cam.follow(K, z=z5, sp=0.55, offx=30, offy=2)                   # Erzo au tiers gauche, de l'air devant lui
        D.fx('lines_d', 48, 'screen', ang=180, n=30, speed=300, len=600, alpha=0.38, color=(250, 245, 235), fadein=3, fadeout=6)
        S.dusty(K, 48, every=4, k='dust_s', back=8)
        D.glitch(2, 0.6)

        def red_card():
            for i in range(16):
                c = Cam(*cam.tup()); sx, sy = c.w2s(K.x, K.y + K.sh.stand_h)
                cw, ch = ui.card_size(dict(who='erzo', threat='MENACE : NÉGLIGEABLE'))
                D.post['hud'] = dict(v=2, amt=1.0, tint=0.0, visor=False, wave=False, gauge=False, radar=False,
                                     card=dict(who='erzo', threat='MENACE : NÉGLIGEABLE', t=60, x=sx - cw * 0.35, y=sy - ch - 40,
                                               edge='#ff1a10', edge_w=7, fond=(4, 0, 60), glitch=1.0 if i < 2 else 0))
                yield 1
            D.post.pop('hud', None)
        now(red_card(), 'fx')
        for k in range(10, 48, 5):                                       # aucun pas sous sa petite voix (252-263)
            sfx(f'combat/pas/pas_gravier_0{1 + (k // 5) % 4}', 0.5, f=P0[5] + k + 2, at=K)
        sfx('combat/whoosh/whoosh_moyen_04', 0.7, f=P0[5] + 30, at=K)
        sub('erzo', 'ARRÊTE DE DIRE ÇA !!!', 'voix/erzo_1', pos='cri', f_end=P0[6], x=1290, maxw=1100)

        # -------------------------------------------------------------- 6. PR de profil : grand direct d'Erzo
        yield from plan(6)
        cam.free()
        K.pose('arme_le_poing'); K.x = xc6 - 4; K.y = 0                 # anticipation : 4 images (302-305)
        F6 = int(round(tf(15.790)))                                     # 306 : accent du morceau
        cut('6', 'PR', (K.x + M.x) / 2 + 4, 29, 23.0, hc=24)
        cam.to(F6 - D.f, 'in', zmul=1.03)
        D.go(D.move(K, x=xc6, dur=F6 - D.f, e='in'))
        yield from D.until(frame=F6)
        K.play('grand_direct', fps=14, loop='once')
        K.x = xc6
        hx, hy = contact(K, M, 'grand_direct', 4, 'fire', label='poing sur le torse ; Metallix ne recule pas')
        nb_frames(hx, hy, 0)
        tint(M, 'qWq')
        cam.to(2, 'out', zmul=1.12)
        cam.shake(20, 14)                                               # + le tremblement du coup (p4) : ≈ 6 % h, diagonale
        u = U()
        D.fx('ring', 16, 'under', x=M.x + 2, y=0.5, r0=0.03 * u, r1=1.15 * u, flat=0.2, width=3.0, alpha=0.85)   # onde de choc au sol (> 1 H)
        D.fx('debris', 30, 'over', x=M.x + 6, y=3, n=16, speed=0.05 * u, ang=22, spread=40, pal='rock', size=0.9, g=0.004 * u)
        dust(M.x + 10, 0, 'dust_l', vx=0.9, layer='under', dur=24)
        sfx('combat/coups/coup_poing_tres_lourd_02', 1.0, at=M, imp=True)
        sfx('combat/metal/metal_masse_02', 1.2, at=M, imp=True)          # médium +3 dB : le coup s'entend aussi sur un téléphone
        sfx('puissance/grondements/tremblement_01', 0.35, start=3.0, dur=1.3, fi=0.02, fo=0.9, align=False, imp=True)   # grave -6 dB
        freeze(7)                                                       # 2 images N/B + arrêt sur image 5 images
        yield 3
        cam.to(12, 'io', zmul=1.0)
        yield 4
        K.pose('grand_direct', k=2)                                     # r1_15 : le poing reste dans le torse 14 images
        D.fx('puff', 18, 'under', x=M.x - 6, y=6, kind='dust_m', vy=-0.12, vx=0.15, alpha=0.5, scale=0.5)        # la poussière retombe
        D.fx('puff', 18, 'under', x=M.x + 16, y=5, kind='dust_m', vy=-0.12, vx=0.25, alpha=0.45, scale=0.45, flip=True, delay=5)
        cam.to(14, 'lin', zmul=1.05)                                    # lente poussée : « il n'a pas bougé »

        # -------------------------------------------------------------- 7. insert TGP du torse (couleurs) : le noyau reste ÉTEINT
        yield from plan(7)
        K.pose('grand_direct', k=2)
        S.core(M, 0.0, dur=2)                                            # le noyau reste ÉTEINT (gris, sans lueur)
        M.core['dark'] = 0.72                                            # l'emblème s'assombrit (contraste avec les plans 13 et 17)
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        z7 = 56.0
        xcore = M.x + M.face * cxc
        cut('7', 'insert TGP torse', xcore - 0.12 * W / z7, M.y + cyc + 2.5, z7, hc=14)   # le gant d'Erzo au bord gauche
        cam.to(48, 'lin', zmul=1.13)                                     # poussée lente (+0,25 %/image)
        # « AUCUNE DONNÉE » en grand (≈ 6,5 % h), juste sous le noyau ; brouillé à son arrivée puis NET les 24 dernières images
        S.scan(48, tint=0.0, msg=dict(text='ANALYSE', mode='analyse', then='AUCUNE DONNÉE', t_switch=14, stable_at=24, plate=True,
                                      size=124, y=0.62),
               glitch_at=(15, 20, 24), visor=False, wave=False, gauge=False, radar=False)
        sfx('puissance/electricite/gresillement_01', 0.55, dur=1.2, fo=0.2)
        sfx('tech/glitch/interference_hf_05', 0.5, f=P0[7] + 16, dur=0.7, fi=0.01, fo=0.15, align=False)
        sfx('tech/bips/gache_electrique_03', 0.18, f=P0[7] + 16, dur=0.45, fi=0.01, fo=0.15)   # « AUCUNE DONNÉE » : bzzz d'erreur (texturé)
        for g_, nm_ in ((15, 'decharge_tesla_01'), (20, 'disjoncteur_03'), (24, 'decharge_tesla_02')):   # l'image saute : étincelles réelles
            sfx(f'puissance/electricite/{nm_}', 0.45, f=P0[7] + g_)
        yield 40
        K.pose('grand_direct', k=3)                                      # le bras commence à revenir (le gant sort du cadre)

        # -------------------------------------------------------------- 8. PM à deux : le revers de main
        yield from plan(8)
        M.core['dark'] = 0.0
        K.pose('grand_direct', k=4)                                     # bras revenu (r1_17)
        z8 = 14.0
        cut('8', 'PM à deux', (K.x + M.x) / 2 + 2, cam.cyg(z8) + 6, z8, hc=30, auto_hc=True)
        yield 6
        # il tourne la tête vers Erzo (une image : r2_12 -> r2_10, miroir car Erzo est à sa gauche)
        M.pose('tourne_la_tete', k=1); M.face = -1
        sfx('tech/servos/servo_gros_45deg_a', 0.5, at=M)
        F8 = int(round(tf(18.701)))                                     # 393 : temps 51 du morceau
        yield from D.until(frame=F8 - 8)
        K.pose('arme_le_poing')                                          # Erzo réarme (image fixe), il ne bouge plus
        xm8 = place_contact(M, K, 'revers_de_main_de_face', lo=3, side=1)        # où Metallix doit être pour que le revers touche
        TL.setdefault('notes_construction', []).append(f'plan 8 : Metallix {M.x:.1f} -> {xm8:.1f} (demi-pas avant le revers)')
        yield from D.until(frame=F8 - 4)
        M.pose('revers_de_main_de_face', k=0); M.face = -1                # armé : le bras en travers de la poitrine
        D.go(D.move(M, x=xm8, dur=4, e='io'))                            # il avance d'un demi-pas en armant
        sfx('combat/whoosh/whoosh_lourd_02', 0.4, f=F8 - 2, at=M, tag='sc')   # grand whoosh du revers (culmine 2 images AVANT le contact) ; la musique lui laisse la place
        yield from D.until(frame=F8)
        M.x = xm8
        M.pose('revers_de_main_de_face', k=1)
        hx, hy = contact(M, K, 'revers_de_main_de_face', 3, 'red', ang=180, label='revers vers la gauche (vers le préau)')
        D.fx('smear', 6, 'over', x=M.x - 4, y=hy - 2, r=17, w=6, a0=-40, a1=60, scheme='red', face=-1, alpha=0.9)
        tint(K, 'qWq')
        sfx('combat/metal/metal_sourd_05', 0.85, at=K, imp=True)
        sfx('combat/coups/coup_lourd_cuir_02', 0.8, at=K, imp=True)
        cam.shake(22, 9)
        freeze(3)
        yield 3
        # Erzo projeté (projete_roule_sonne, une seule fois) : culbute étalée sur un long vol en cloche (r16_1 -> r16_6), il
        # retombe ASSIS (r16_7, yeux en croix) 5 images avant le pilier, glisse un peu et le percute : les ÉTOILES (r16_8)
        # n'arrivent qu'au choc (F9c)
        x0 = K.x
        F9c = int(round(tf(20.171)))                                     # 437 : temps 55 du morceau = choc contre le pilier
        f0 = D.f                                                         # 396
        f_land = F9c - 5                                                 # 432 : il touche le sol (assis)
        K.face = 1
        frames_at(K, 'projete_roule_sonne', [(f0, 0), (f0 + 3, 1), (f0 + 10, 2), (f0 + 17, 3), (f0 + 24, 4), (f0 + 30, 5),
                                             (f_land, 6), (F9c, 7)], air=True)
        x_end = X_PIL + 13
        x_land = x_end + 11.0

        def flight():
            for f in range(f0 + 1, F9c + 1):
                if f < f_land:                                           # vol en cloche : monte, retombe
                    u = (f - f0) / (f_land - f0)
                    x = x0 + (x_land - x0) * (1 - (1 - u) ** 1.35)
                    hb = 3 + 20 * 4 * u * (1 - u) - 3 * u
                else:                                                    # assis, il glisse en freinant jusqu'au pilier
                    u = (f - f_land) / (F9c - f_land)
                    x = x_land + (x_end - x_land) * ease(u, 'out')
                    hb = 0.0
                K.x = x
                if f >= f_land:
                    K.air = False; K.y = 0.0
                else:
                    fr0 = bbox(K)[2] - K.y
                    K.y = max(hb, 0.0) - fr0
                yield 1
        now(flight())
        sfx('combat/whoosh/whoosh_lourd_01', 0.7, f=D.f + 1, at=K)

        def whip():                                                      # le fouetté démarre en 2 images, puis suit
            for sp_ in (0.12, 0.25, 0.4, 0.5):
                cam.sp = sp_; yield 1
        cam.follow(K, z=11.0, sp=0.12, sz=0.25, offx=-26)
        now(whip(), 'fx')

        # -------------------------------------------------------------- 9a. PE en PLONGÉE depuis la tour : la trajectoire d'Erzo
        # passe loin DEVANT Evan (80 unités plus près de nous) ; Evan se baisse quand il passe, puis se tourne vers lui
        yield from plan(9)
        set_view('plongee')
        show(E, K, M, L, A, DK)
        z9 = 6.4
        cam.free()
        cut('9a', 'PE plongée qui suit', K.x - 34, de.cy_plongee(z9, 0.74), z9, hc=560)

        def pan_plongee():                                               # panoramique qui suit Erzo (cadrage de plongée gardé)
            while D.f < F9c - 3:
                tx = max(K.x - 30, X_PIL + 52)                           # se pose quand le pilier entre dans le cadre
                cam.cx += (tx - cam.cx) * 0.35
                yield 1
        now(pan_plongee(), 'fx')
        f_pass = next((f for f in range(f0, f_land) if x0 + (x_land - x0) * (1 - (1 - (f - f0) / (f_land - f0)) ** 1.35) < E.x + 34), f0 + 14)
        f_past = next((f for f in range(f0, f_land) if x0 + (x_land - x0) * (1 - (1 - (f - f0) / (f_land - f0)) ** 1.35) < E.x - 26), f_land - 4)
        TL.setdefault('notes_construction', []).append(f'plan 9a : Erzo passe devant Evan de {f_pass} à {f_past} (Evan se baisse)')
        yield from D.until(frame=max(D.f, f_pass))
        E.face = 1; E.raw('r0_19')                                       # il se baisse (s_accroupit, une seule fois)
        yield 1
        E.pose('s_accroupit', k=2)
        yield from D.until(frame=max(D.f + 1, f_past))
        E.face = -1; E.pose('sursaut', k=0)                              # Erzo passé : il se retourne vers lui, surpris
        yield 3
        E.pose('sursaut', k=1)                                           # se reprend, fléchi (image fixe)
        yield from D.until(frame=f_land)
        sfx('combat/chutes/chute_corps_sol_01', 0.75, at=K)              # il retombe assis sur le gravier
        dust(K.x + 4, 0, 'dust_m', vx=0.5, dur=14)
        S.dusty(K, F9c - D.f, every=2, k='skid', back=-4)
        sfx('combat/chutes/glissade_terre_01', 0.55, at=K)
        yield from D.until(frame=F9c - 3)
        # -------------------------------------------------------------- 9b. PM de la cour : le pilier plie ; Evan, au fond, le désigne
        set_view('cour')
        z9b = 14.0
        cut('9b', 'PM (autre axe)', X_PIL + 0.12 * W / z9b, cam.cyg(z9b) + 10, z9b, hc=30, auto_hc=True)
        cam.to(32, 'lin', zmul=1.06)
        yield from D.until(frame=F9c)
        IMP[0] = None
        GEO['erzo_au_pilier'] = F9c
        decal('cour', 'pilier_plie', X_PIL, 20, -24)                     # plie à hauteur du corps d'Erzo, pas au-dessus de lui
        decal('cour', 'dirt', X_PIL + 6, -6, 16)
        K.x = x_end
        E.face = -1; E.pose('choque')                                    # il désigne Erzo (image fixe jusqu'à la coupe)
        cam.shake(16, 10)
        dust(X_PIL - 4, 4, 'dust_l', vx=-0.5, layer='under', dur=24)     # poussière DERRIÈRE et sur les côtés : Erzo reste visible
        dust(X_PIL + 30, 0, 'dust_m', vx=0.8, layer='under', dur=20)
        D.fx('debris', 30, 'over', x=X_PIL, y=22, n=10, speed=0.02 * U(), ang=120, spread=110, pal='dark', size=0.7, g=0.0016 * U())
        de.feuilles(D, 60, X_PIL, 40, 0, n=12, souffle=1.6, vent=-0.3, chute=0.3, etendue=(26, 20, 40))
        sfx('combat/sol/craquement_sec_02', 0.9, at=K)
        sfx('combat/sol/fracas_bois_01', 0.8, at=K)
        sfx('combat/chutes/impact_mur_01', 0.7, at=K)
        sfx('puissance/debris/debris_bois_01', 0.6, f=F9c + 5, at=K, dur=1.4, fo=0.5)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.45, f=F9c + 3, start=0.5, dur=1.6, fi=0.05, fo=0.6)
        yield from D.until(frame=F9c + 9)
        K.y = 0; K.air = False

        # -------------------------------------------------------------- 10. GP : Erzo sonné, une feuille se pose sur sa tête
        yield from plan(10)
        show(E, K, M, L, A, DK)
        E.pose('choque'); E.face = -1                                    # (hors champ, à droite) il regarde toujours Erzo
        K.pose('sonne_etoiles'); K.face = 1; K.x = x_end; K.y = 0
        S.rim(K, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        z10 = 28.0
        cx, cy = frame_on(K, z10, sx=0.64, eye=0.38, eye_k=0.72)
        cut('10', 'GP', cx, cy, z10, hc=20)
        cam.to(67, 'lin', zmul=1.04)                                      # lente poussée (le plan n'est jamais figé)
        D.fx('motes', 67, 'over', kind='dust', n=18, wind=(0.3, -0.4), alpha=0.6)
        dust(K.x - 12, 12, 'dust_m', vy=-0.15, alpha=0.5, dur=30, layer='under')
        hpx, hpy = head_point(K)
        de.feuilles(D, 67, K.x - 3, 3, 0, n=6, souffle=0.05, vent=0.0, chute=3.0, etendue=(46, 1, 30), taille=0.8, sol=0.4)   # débris de papier au sol
        leaf = D.fx('ecole_feuilles', 80, 'over', x=float(hpx), y=float(hpy + 20), d=0.0, n=1, souffle=0.0, vent=0.0, chute=0.8,
                    etendue=(0.0, 0.0, 0.0), lum='crepuscule', vue='cour', taille=1.0, sol=float(hpy - 2.0))   # LA feuille : sur sa tête
        leaf['p']['x'] = float(hpx) - leaf_drift(leaf)                   # départ décalé : elle se POSE sur la tête
        decal('cour', 'dirt', K.x - 10, -3, 12)
        yield 1
        sub('erzo', "J'suis même pas assez dans le combat…", 'voix/erzo_1', f_end=P0[11], x=650, maxw=1150)
        D.fx('shade', P0[11] - D.f, 'under', y0=0.70, y1=0.96, amt=0.3, color=LIGHT, x0=0.03, x1=0.66)   # éclaircit le DÉCOR seul, sous le texte
        sfx('ambiance/papier/papier_froisse_01', 0.35, f=P0[10] + 36, start=0.2, dur=0.9, fo=0.3)

        # -------------------------------------------------------------- 11. TGP Evan « Ok. À moi, le grille-pain. »
        yield from plan(11)
        S.rim(K, **RIM_CHAUD)
        E.face = 1; E.pose('en_garde_de_face'); E.x = X_EVAN; E.y = 0; E.d = 0.0     # (il s'est avancé vers la cour)
        S.rim(E, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        z11 = 34.0
        cx, cy = frame_on(E, z11, sx=0.28, eye=0.36)
        cut('11', 'TGP', cx, cy, z11, hc=22)                               # la cour claire derrière lui (pas le mur du préau)
        cam.to(60, 'out', z=36.0)
        S.members(8, dur=60)
        for (a0, n) in ((0, 7), (11, 6), (21, 9), (35, 5), (45, 8)):      # aura bleue faible qui clignote
            D.fx('aura', n, 'under', attach=E, delay=a0, scheme='blue', h=E.sh.stand_h * 1.4, w=E.sh.stand_w * 0.8, power=0.45, fadein=2, fadeout=2)
        sfx('puissance/vent/souffle_bref_03', 0.35, f=P0[11] + 1)
        yield 2
        sub('evan', 'Ok. À moi, le grille-pain.', 'voix/evan_1', f_end=P0[12], x=1420, maxw=900)
        D.fx('shade', P0[12] - D.f, 'under', y0=0.68, y1=0.96, amt=0.55, color=LIGHT, x0=0.50, x1=0.98)   # le décor seul (jamais le sprite)

        # -------------------------------------------------------------- 12a. TGP des chaussures : le départ
        yield from plan(12)
        S.rim(E, **RIM_CHAUD)
        K.pose('sonne_etoiles')
        M.pose('idle'); M.face = -1
        E.face = 1; E.pose('accroupi'); E.y = 0                          # il se ramasse, tout bas
        cut('12a', 'TGP chaussures', E.x + 5, 6.5, 40.0, hc=6)
        D.fx('puff', 6, x=E.x - 5, y=0, kind='dust_s', vx=-0.2, scale=0.5)
        yield 5
        E.play('sprint', fps=24, loop='loop')
        xk1 = contact_x(E, M, 'coup_de_pied_haut', y=0.0)
        E.face = 1
        path(E, [(D.f, X_EVAN, 0), (D.f + 6, X_EVAN + 30, 0), (P0[13] - 6, xk1 - 40, 0), (P0[13], xk1 - 9, 0)], e='lin')
        u = U()
        D.fx('ring', 10, 'under', x=X_EVAN + 2, y=0.5, r0=0.03 * u, r1=0.5 * u, flat=0.3, color=(255, 210, 140), width=3.0, alpha=0.9)   # anneau de départ
        D.fx('ring', 8, 'under', delay=2, x=X_EVAN + 2, y=0.5, r0=0.02 * u, r1=0.35 * u, flat=0.3, color=(255, 240, 220), width=2.0, alpha=0.8)
        D.fx('puff', 14, 'under', x=X_EVAN - 4, y=0, kind='dust_m', vx=-1.2, flip=True, scale=0.9)
        sc_ = 7.0 / (cam.z * cam.zmul)                                  # débris à l'échelle de l'ÉCRAN (comme dust())
        for k_ in range(8):                                             # 8 petits graviers projetés en arrière, vite
            D.fx('debris', 12, 'over', delay=k_ % 3, x=X_EVAN - 1 - k_ * 0.6, y=0.5 + (k_ % 3) * 0.6, n=1, speed=(0.05 + 0.012 * k_) * u,
                 ang=160 + (k_ * 7) % 25, spread=10, pal='rock', size=0.6 * sc_, g=0.003 * u)
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.65, at=E)
        sfx('combat/chutes/glissade_terre_04', 0.5, f=D.f + 1, at=E)
        yield from D.until(frame=606)
        # -------------------------------------------------------------- 12b. PM au ras du sol : la caméra court avec lui
        z12 = 13.0
        cut('12b', 'PM ras du sol', E.x + 24, cam.cyg(z12) + 3, z12, hc=19)   # caméra un peu plus haute : Luna (au fond) bien au-dessus de sa course
        cam.follow(E, z=z12, sp=0.55, offx=24, offy=1)
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.55; E.trail_step = 1
        D.fx('trail', 28, 'under', attach=E, off=(0, E.mid), len=10, w=8, scheme='blue', alpha=0.85)
        D.fx('lines_d', 28, 'screen', ang=180, n=34, speed=380, len=700, alpha=0.4, fadein=2, fadeout=4)
        S.dusty(E, 26, every=2, k='dust_s', back=6)
        sfx('combat/whoosh/dash_ultra_rapide_04', 0.65, f=D.f + 4, at=E)
        sfx('combat/pas/pas_gravier_02', 0.35, f=D.f + 2, at=E)

        def furrow():                                                    # le sillon grandit DERRIÈRE lui
            last = E.x - 8
            for i in range(26):
                if i % 2 == 1 and E.x - 8 > last + 4:
                    decal('cour', 'sillon', last, 0, (E.x - 8) - last); last = E.x - 8
                yield 1
        now(furrow(), 'fx')

        # -------------------------------------------------------------- 13a. PM au ras du gravier : rafale, coup 1 au torse
        yield from plan(13)
        E.trail_n = 0
        M.pose('idle'); M.face = -1
        F13 = [int(round(tf(t))) for t in (26.953, 27.319, 27.684)]     # 640, 651, 662 : accent, croche, accent
        z13 = 16.0
        mid = (E.x + M.x) / 2
        cut('13a', 'PM ras du gravier', mid - 4, cam.cyg(z13) + 5, z13, hc=14, roll=1.5, auto_hc=True)
        cam.to(17, 'io', cx=mid + 16, roll=-1.0, zmul=1.05)              # glisse latérale + premier plan qui défile : l'orbite
        S.dusty(E, 5, every=2, k='skid', back=-2)
        yield from D.until(frame=F13[0] - 5)
        xk1 = contact_x(E, M, 'coup_de_pied_haut', y=0.0)
        E.play('coup_de_pied_haut', fps=12, loop='once')
        D.go(D.move(E, x=xk1, dur=5, e='in'))
        keep_clear(E, M, 4)                                              # le pied ne touche qu'À l'image d'impact
        yield from D.until(frame=F13[0])
        E.x = xk1
        hx, hy = contact(E, M, 'coup_de_pied_haut', 2, 'blue', label='au torse (r13_21, pied à hauteur du noyau)')
        D.fx('smear', 5, 'over', x=E.x + 6, y=hy - 4, r=14, w=5, a0=-70, a1=20, scheme='blue', face=1)
        tint(M, 'qWq')
        S.core_blip(M, dur=5, peak=0.9)
        sfx('combat/coups/coup_leger_fouette_01', 0.9, at=M, imp=True)
        sfx('combat/metal/metal_clank_01', 0.75, at=M, imp=True)
        sfx('combat/coups/coup_poing_lourd_02', 0.8, at=M, imp=True)      # le corps : un coup sourd et rond sous le clank
        freeze(2)
        yield 2
        # la jambe finit sa course SUR PLACE (r13_22, r13_23) ; le coup REPOUSSE Metallix (il glisse en arrière en vacillant,
        # poussière sous ses pieds) : il y a maintenant 20 unités ou plus entre la chaussure d'Evan et son tibia
        frames_at(E, 'coup_de_pied_haut', [(D.f, 3), (D.f + 2, 4)])
        M.pose('recule_en_fente'); M.face = -1

        def sway():
            for r_ in (2.5, 4.0, 3.0, 1.5, 0.5, 0.0):
                M.rot = r_; yield 1
        now(sway(), 'fx')
        x_e = E.x
        mx_s = M.x
        xt_rel = place_contact(E, M, 'glissade_tacle', lo=4, y=0.0, side=-1) - M.x    # glissade au contact : x relatif à Metallix
        E.x = x_e
        need = x_e + 22.0 - xt_rel - mx_s                                # la glissade démarre >= 22 unités avant le contact
        recul = min(15.0, max(12.0, need))                               # Metallix repoussé de 12-15 unités…
        e_back = max(0.0, need - recul)                                  # … et Evan retombe un peu en arrière de son coup
        mx_t = mx_s + recul
        xt2 = mx_t + xt_rel
        D.go(D.move(M, x=mx_t, dur=5, e='out'))
        if e_back > 0: D.go(D.move(E, x=x_e - e_back, dur=3, e='out'))
        dust(mx_s - 2, 0, 'skid', vx=-0.4, layer='under', dur=12)
        sfx('combat/chutes/glissade_pierre_05', 0.25, f=D.f + 1, at=M, dur=0.4, fo=0.2)
        TL.setdefault('notes_construction', []).append(f'plan 13a : Metallix repoussé de {recul:.1f}, Evan recule de {e_back:.1f} ; '
                                                       f'glissade de {xt2 - x_e + e_back:.1f} unités jusqu\'à {xt2:.1f}')
        yield from D.until(frame=F13[1] - 6)
        E.raw('r0_20')                                                   # 645 : il se jette au sol (une image accroupie)
        yield 1
        frames_at(E, 'glissade_tacle', [(D.f, 0), (D.f + 2, 1), (F13[1], 2)])   # 646 : glissade, pieds devant
        D.go(D.move(E, x=xt2, dur=F13[1] - D.f, e='out'))
        keep_clear(E, M, F13[1] - D.f - 1)
        S.dusty(E, 6, every=2, k='skid', back=10)
        sfx('combat/chutes/glissade_terre_06', 0.3, at=E)
        yield from D.until(frame=F13[1])
        # -------------------------------------------------------------- 13b. GP x2 : coup 2 aux jambes, contact au centre du cadre
        E.x = xt2; M.rot = 0.0; M.x = mx_t
        hx2, hy2 = S.contact_point(E, M, S.move_def(E, 'glissade_tacle'))[1:3]
        z13b = 24.0
        cut('13b', 'GP', hx2 + 1.0, hy2 + 8.0, z13b, hc=14)              # le point de contact au centre (45-50 % de la largeur)
        hx, hy = contact(E, M, 'glissade_tacle', 2, 'blue', ang=0, label='aux jambes : la chaussure touche le tibia (1er contact) ; Metallix vacille')
        D.fx('flash', 2, 'screen', color=(255, 255, 255), alpha=0.35)    # flash LOCAL (la seule image blanche pleine : au 3e coup)
        tint(M, 'qWq')
        S.core_blip(M, dur=5, peak=0.9)
        sfx('combat/coups/coup_leger_fouette_02', 0.9, at=M, imp=True)
        sfx('combat/metal/metal_clank_02', 0.75, at=M, imp=True)
        sfx('combat/coups/coup_poing_lourd_05', 0.8, at=M, imp=True)      # le corps : un coup sourd et rond sous le clank

        def wobble():
            for r_ in (5, -4, 3.5, -2.5, 1.2, 0):
                M.rot = r_; yield 1 if abs(r_) < 2 else 2
        now(wobble(), 'fx')
        freeze(4)                                                        # la chaussure reste sur le tibia pendant l'arrêt sur image
        yield 4
        # 655 : le nuage du tacle jaillit (r9_17, r9_18) puis S'ÉTEINT (nuage pixel qui se dissipe en 9 images) ; Evan se relève
        # DERRIÈRE lui ; Metallix se remet en garde (r4_6, redressé) ; coup de pied au visage r13_21 (pied à hauteur de tête)
        frames_at(E, 'glissade_tacle', [(D.f, 3), (D.f + 1, 4)])
        lr_, lh_ = E.sh.lead_point('r9_17', E.sh.anim('glissade_tacle')['faces'], False)
        D.fx('puff', 10, 'over', delay=2, x=E.x + E.face * (lr_ - 9), y=3.0, kind='white_m', scale=0.42, vx=0.25, vy=0.15, alpha=0.95)
        D.fx('puff', 9, 'over', delay=3, x=E.x + E.face * (lr_ - 3), y=2.0, kind='dust_m', scale=0.36, vx=0.45, vy=0.1, alpha=0.75, flip=True)
        cam.to(6, 'io', cy=hy2 + 12.0, cx=hx2 + 3, zmul=0.86)            # on recule un peu : on le voit se relever
        yield 2
        M.pose('neutre'); M.face = -1; M.rot = 0.0                       # 657 : il se redresse, bras le long du corps (« même pas mal »)
        xk3 = place_contact(E, M, 'coup_de_pied_visage', lo=3, y=0.0, side=-1)
        E.raw('r0_21'); E.air = False; E.y = 0
        D.go(D.move(E, x=min(xk3, E.x + 6), dur=5, e='io'))
        keep_clear(E, M, 4)
        yield 1
        E.raw('r0_20')
        yield 1
        E.raw('r0_19')
        yield 1
        frames_at(E, 'coup_de_pied_haut', [(D.f, 1), (D.f + 1, 2)])     # 660 r13_20, 661 r13_21 : la jambe monte
        keep_clear(E, M, F13[2] - D.f - 1)                               # (après frames_at : elle voit l'image affichée)
        sfx('combat/whoosh/whoosh_rapide_02', 0.6, at=E)
        yield from D.until(frame=F13[2])
        # -------------------------------------------------------------- 13c. TGP : coup 3 au visage (le pied ET la tête dans le cadre)
        E.x = xk3; E.y = 0.0
        E.play('coup_de_pied_haut', fps=0, loop='once', air=False)
        E.noblur = M.noblur = True                                       # contact net, sans flou de bougé
        hx, hy = contact(E, M, 'coup_de_pied_visage', 3, 'blue', label='au visage (r13_22 : le pied frappe la tête de Metallix redressé) : le plus lourd')
        z13c = 32.0
        cut('13c', 'TGP', hx - 1.0, hy + 1.0, z13c, hc=12)               # point de contact au centre de l'image (≈ 50 % h)
        white(1, delay=1)                                                # 662 contact net ; 663 blanc
        tint(M, 'q')                                                     # un seul voile, à l'image de contact
        D.fx('smear', 5, 'under', delay=1, x=E.x + 4, y=hy - 6, r=13, w=4, a0=-70, a1=25, scheme='blue', face=1, alpha=0.6)   # arc DERRIÈRE la jambe
        S.core_blip(M, dur=6, peak=1.0)
        sfx('combat/coups/coup_poing_tres_lourd_03', 1.0, at=M, imp=True)
        sfx('combat/metal/metal_masse_03', 0.9, at=M, imp=True)
        sfx('combat/metal/metal_sourd_06', 1.2, at=M, imp=True)         # du corps : le plus lourd des trois, aussi sur 400 ms
        sfx('puissance/grondements/tremblement_01', 0.3, start=3.0, dur=0.7, fi=0.02, fo=0.5, align=False, imp=True)   # queue grave
        freeze(4)
        yield 4
        E.noblur = M.noblur = False

        def snap():                                                      # la tête de Metallix part en arrière
            for r_ in (-6, -5, -3.5, -2, -1, 0):
                M.rot = r_; yield 2
        now(snap(), 'fx')
        M.pose('recule_en_fente')                                        # il encaisse : buste en arrière, repoussé
        D.go(D.move(M, dx=8, dur=6, e='out3'))
        dust(M.x - 4, 0, 'skid', vx=0.5, layer='under', dur=12)
        cam.to(4, 'out', cx=cam.cx + 4, zmul=0.94)
        # Evan rebondit en arrière (montée : saute_monte ; descente : tombe)
        E.play('saute_monte', fps=10, loop='once', air=True)
        arc_path(E, D.f, D.f + 6, (E.x, E.y), (E.x - 12, 13.0), 0.0, e='out')

        # -------------------------------------------------------------- 14 (+ 15a, même plan). PM : il retombe ; respiration
        yield from plan(14)
        M.rot = 0
        z14 = 13.0
        cut('14', 'PM (continu jusqu\'à 15b)', (E.x + M.x) / 2 + 4, cam.cyg(z14) + 7, z14, hc=30, auto_hc=True)
        cam.to(14, 'out', z=12.4)                                        # léger recul pendant sa chute
        yield 2
        E.play('tombe', fps=0, loop='once', air=True)                   # au sommet seulement
        fall(E, D.f, D.f + 11, (E.x, E.y), (E.x - 8, 0.0))
        yield from D.until(frame=684)
        E.pose('accroupi_atterrissage_de_face'); E.y = 0; E.air = False
        dust(E.x + 7, 0, 'dust_s', vx=0.7, layer='under', dur=12)        # petites bouffées au ras du sol, sur les côtés
        dust(E.x - 7, 0, 'dust_s', vx=-0.7, flip=True, layer='under', dur=12)
        sfx('combat/pas/atterrissage_terre_01', 0.5, at=E)
        yield 4
        # 688 : Metallix se redresse en garde : un PAS, dit par le changement de pose (2 unités), poussière au pied arrière
        M.pose('garde'); M.face = -1; M.x += 2.0
        sfx('tech/pas_robot/pas_metal_beton_02', 0.35, at=M)             # un pas, léger : le plan reste sous les coups
        dust(M.x + 7, 0, 'dust_s', vx=0.35, layer='under', dur=14)
        cam.to(38, 'lin', zmul=1.08)                                     # respiration : poussée continue (+0,2 %/image)
        D.fx('motes', 38, 'over', kind='dust', n=16, wind=(0.4, -0.5), alpha=0.6, fadein=4, fadeout=6)   # la poussière retombe
        yield from D.until(frame=700)
        E.face = 1; E.raw('r0_20')                                       # il se remet de profil, ramassé : prêt à bondir
        yield from D.until(frame=708)
        ex_, ey_ = eye_of(E)
        D.fx('flare', 8, 'over', x=ex_, y=ey_, size=34, scheme='blue')   # « ting » dans l'œil, juste avant d'attaquer (ref §7.2)

        # -------------------------------------------------------------- 15a. (même plan) : saut sec, viseur, homing 1, glissade
        yield from plan(15)
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=15, sous_plan='15a (sans coupe : suite du 14)',
                                 valeur='PM', z=round(cam.z, 2), coupe=False))
        CUT[0] = '15a'
        F15 = [int(round(tf(30.610))), int(round(tf(31.341)))]           # 750, 772 : temps fort 84 puis accent du temps 86
        yield from D.until(frame=F15[0] - 24)                            # 726 : il bondit (montée sèche 11 images)
        E.play('saute_monte', fps=8, loop='once', air=True)
        apex = (E.x + 8, 40.0)
        path(E, [(D.f, E.x, 0.0), (D.f + 11, apex[0], apex[1])], e='out')
        cam.to(13, 'out', cy=cam.cy + 0.13 * H / (cam.z * cam.zmul))   # la caméra monte avec le saut (13 % de la hauteur)
        sfx('combat/pas/saut_complet_terre_01', 0.5, at=E)
        dust(E.x, 0, 'dust_m', vx=0.0, layer='under', dur=14)
        yield 3
        S.homing_lock(M, dur=F15[0] - D.f)                               # SON viseur bleu claque pendant la montée
        sfx('tech/bips/gache_electrique_02', 0.3, f=D.f + 3, at=M, dur=0.3, fo=0.1)
        yield from D.until(frame=F15[0] - 11)                            # 739 : sommet (2 images)
        cam.to(9, 'io', zmul=cam.zmul * 1.18, cx=(apex[0] + M.x) / 2 + 4)  # poussée x1,2 sur le verrouillage
        yield 2
        xh1 = contact_x(E, M, 'homing_attack', y=0.0)
        E.y = apex[1]
        E.play('homing_attack', fps=10, loop='once', air=True)           # image 3 (contact) 9 images plus tard
        path(E, [(D.f, E.x, apex[1]), (F15[0], xh1, 1.0)], e='in')
        keep_clear(E, M, F15[0] - D.f - 1)                               # la boule ne touche sa tête qu'à l'image d'impact
        E.trail_n = 3; E.trail_sil = (255, 170, 60); E.trail_alpha = 0.5
        cam.to(9, 'in', cy=cam.cyg(cam.z * cam.zmul) + 10)
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.55, f=F15[0] - 2, at=E)   # whoosh riche (le tube sifflant sonnait comme un sinus), culmine avant le contact
        yield from D.until(frame=F15[0])
        E.x = xh1; E.y = 1.0
        hx, hy = contact(E, M, 'homing_attack', 3, 'blue', ang=-20, label='homing 1 : Metallix glisse vers la droite')
        tint(M, 'qWrq')
        S.core_blip(M, dur=6, peak=1.0)
        M.pose('recule_en_fente'); M.face = -1
        sfx('combat/metal/metal_clank_05', 0.9, at=M, imp=True)
        sfx('combat/coups/coup_poing_lourd_04', 0.8, at=M, imp=True)
        freeze(3)
        yield 3
        t_m15 = D.go(D.move(M, dx=130, dur=16, e='out'))                 # il glisse vers la droite (Luna est au fond, à gauche)
        S.dusty(M, 8, every=2, k='skid', back=-6)
        sfx('combat/chutes/glissade_pierre_05', 0.4, f=D.f + 1, at=M, dur=0.7, fo=0.3)
        cam.follow(M, z=cam.z, sp=0.33, sz=0.0, offx=-24, offy=8)        # panoramique qui suit la glissade (ressort ~3 images)
        E.trail_n = 0
        E.play('boule_saut', fps=20, loop='loop', air=True)              # il RICOCHE en boule vers l'arrière-haut (jamais à travers lui)
        t_e15 = path(E, [(D.f, E.x - 3, 4.0), (D.f + 10, E.x - 20, 40.0)], e='out')
        yield from D.until(frame=759)
        t_m15.alive = False; t_e15.alive = False                         # raccord : on reprend les deux mouvements dans l'autre décor
        # -------------------------------------------------------------- 15b. raccord dans le mouvement au pied de la tour
        set_view('tour')
        show(E, M)
        M.pose('recule_en_fente'); M.face = -1; M.x = TOUR_MX - 52; M.y = 0; M.rot = 0
        M.noblur = True                                                  # opaque et net à la coupe (pas de flou de mouvement)
        z15b = 7.5
        cut('15b', 'PM', TOUR_MX - 22, cam.cyg(z15b) + 14, z15b, hc=34, auto_hc=True)
        D.go(D.move(M, x=TOUR_MX, dur=7, e='out3'))                       # il finit sa glissade (entré par la gauche)
        S.dusty(M, 7, every=2, k='skid', back=-6)
        decal('tour', 'sillon', TOUR_MX - 66, 0, 60)
        # la boule continue son arc SANS s'arrêter : elle arrive de l'avant-gauche (plus près de la caméra), monte encore
        # 2 images, puis plonge sur lui : la poussée va vers la droite ET vers le fond (le mur)
        E.play('boule_saut', fps=20, loop='loop', air=True)
        mx_s = M.x; M.x = TOUR_MX
        xh2 = contact_x(E, M, 'homing_attack', y=1.0)
        M.x = mx_s
        f_a = D.f
        kf = [(f_a, TOUR_MX - 74, 36.0, -42.0), (f_a + 2, TOUR_MX - 70, 41.0, -40.0), (F15[1], xh2, 1.0, 0.0)]

        def ball_in():
            for f in range(f_a, F15[1] + 1):
                if f <= kf[1][0]:
                    u = (f - kf[0][0]) / max(1, kf[1][0] - kf[0][0]); uy = ease(u, 'out')
                else:                                                    # plongée continue (jamais suspendue en l'air)
                    u = ((f - kf[1][0]) / max(1, kf[2][0] - kf[1][0])) ** 1.25; uy = u
                k0, k1 = (kf[0], kf[1]) if f <= kf[1][0] else (kf[1], kf[2])
                E.x = k0[1] + (k1[1] - k0[1]) * u; E.y = k0[2] + (k1[2] - k0[2]) * uy; E.d = k0[3] + (k1[3] - k0[3]) * u
                yield 1
        E.x, E.y, E.d = kf[0][1], kf[0][2], kf[0][3]
        now(ball_in())
        yield 3
        M.noblur = False
        yield from D.until(frame=F15[1] - 6)
        frames_at(E, 'homing_attack', [(D.f, 2), (F15[1], 3)], air=True)   # boule enflammée, puis l'éclair au contact
        keep_clear(E, M, F15[1] - D.f - 1)                               # la boule ne le touche qu'à l'image d'impact
        E.trail_n = 3; E.trail_sil = (255, 170, 60); E.trail_alpha = 0.5
        sfx('combat/whoosh/dash_ultra_rapide_05', 0.8, f=F15[1] - 2, at=E)
        yield from D.until(frame=F15[1])
        # -------------------------------------------------------------- 15c. PR sur le 2e impact : Metallix enfoncé dans le mur
        E.x = xh2; E.y = 1.0; E.d = 0.0
        cut('15c', 'PR', M.x - 4, M.y + 18, 20.0, hc=20)
        hx, hy = contact(E, M, 'homing_attack', 4, 'blue', ang=-15, label='homing 2 : contre le pied de la tour (poussé vers la droite et le fond)')
        nb_frames(hx, hy, -15, big=1.1)
        tint(M, 'qWrrq')
        S.core_blip(M, dur=8, peak=1.0)
        D.fx('ring', 12, 'under', x=M.x + 3, y=24, d=10.0, r0=3, r1=34, flat=1.0, width=3.0, alpha=0.85, color=(235, 240, 255))   # onde sur le mur
        decal('tour', 'mur_cratere', M.x + 5, 30, 28)
        decal('tour', 'dirt', M.x, -4, 16)

        def push_in():                                                   # poussé vers la droite ET vers le fond : il s'enfonce
            for i, (dxp, y_, d_) in enumerate(((2.0, 3.5, 5.0), (3.5, 7.0, 9.5))):
                M.x = TOUR_MX + dxp; M.y = y_; M.d = d_; yield 1
        now(push_in(), 'fx')
        M.shadow = False
        D.fx('debris', 34, 'over', x=M.x + 6, y=30, d=8.0, n=16, speed=0.05 * U(), ang=40, spread=80, pal='rock', size=0.8, g=0.005 * U())
        dust(M.x + 16, 2, 'dust_l', vx=0.8, dur=24, layer='under')
        cam.shake(24, 16)
        # la résonance et les gravats s'éteignent DANS les 0,3 s de quasi-silence (781-795) : rien ne déborde sur le cri de Darky
        sfx('combat/metal/metal_tres_lourd_03', 1.0, at=M, imp=True, dur=0.62, fo=0.25)
        sfx('combat/chutes/impact_mur_02', 0.9, at=M, imp=True)
        sfx('puissance/debris/impact_mur_pierre_01', 0.8, f=F15[1] + 2, at=M, imp=True, dur=0.6, fo=0.3)
        freeze(8)                                                        # 2 images N/B + arrêt sur image 6 images, en PR
        yield 8
        cam.to(16, 'io', z=7.0, cx=TOUR_MX - 62, cy=cam.cyg(7.0) + 13)   # recul
        decal('tour', 'mur_fissure', M.x - 8, 44, 40)
        # Evan rebondit en boule loin vers l'arrière-gauche, se déroule en tombant, atterrit (loin : il a de l'élan au plan 19)
        E.trail_n = 0
        E.play('boule_saut', fps=20, loop='loop', air=True)
        path(E, [(D.f, E.x, 1.0), (D.f + 10, E.x - 60, 30.0)], e='out')
        sfx('puissance/debris/retombee_pierres_02', 0.5, f=D.f + 10, at=M)
        yield 10
        E.play('tombe', fps=0, loop='once', air=True)
        fall(E, D.f, D.f + 10, (E.x, E.y), (TOUR_MX - 150, 0.0))
        yield 10
        E.play('atterrit', fps=12, loop='once', air=False); E.y = 0
        dust(E.x + 6, 0, 'dust_s', vx=0.6, layer='under', dur=12)
        dust(E.x - 6, 0, 'dust_s', vx=-0.6, flip=True, layer='under', dur=12)
        sfx('combat/pas/atterrissage_beton_01', 0.5, at=E)

        # -------------------------------------------------------------- 16. GP Darky « VAS-Y EVAN, DÉFONCE-LE !!! » (sous le préau)
        yield from plan(16)
        set_view('cour')
        show(DK)
        DK.face = 1; DK.pose('secoue_le_poing', k=0); DK.d = 0.0        # visage de 3/4 dégagé (lunettes, moustache) ; gros plan au premier plan
        S.rim(DK, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        z16 = 28.0
        cx, cy = frame_on(DK, z16, sx=0.30, eye=0.34, eye_k=0.8)
        cut('16', 'GP', cx, cy, z16, hc=20)
        cam.to(58, 'out', z=30.0)
        sub('darky', 'VAS-Y EVAN, DÉFONCE-LE !!!', 'voix/darky_0603_2', pos='cri', f_end=P0[17], x=1380, maxw=1000)   # son cri (« ON PEUT PAS REGARDER… »)
        frames_at(DK, 'secoue_le_poing', [(D.f, 0), (D.f + 7, 1)])       # le poing part UNE fois sur « DÉFONCE-LE », puis image fixe

        # -------------------------------------------------------------- 17. TGP : le noyau s'allume en grand, puis les yeux
        yield from plan(17)
        set_view('tour')
        show(E, M)
        S.rim(DK, **RIM_CHAUD); DK.d = D_DARKY
        M.sx = M.sy = 1.0; M.rot = 0; M.d = 0.0
        M.pose('face_tete_basse'); M.face = 1; M.x = TOUR_MX + 3; M.y = 7.0     # de face dans le creux, l'emblème bien visible
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        z17 = 44.0
        cut('17', 'TGP torse', M.x + M.face * cxc, M.y + cyc + 0.6, z17, hc=14)
        cam.to(56, 'lin', zmul=1.06)
        emitter(56, 6, lambda i: cam.shake(4 + i * 0.12, 7))
        yield 3
        S.core(M, 1.0, dur=10)
        # le noyau GRONDE et monte (pas de bip) : montée électrique réelle (prise dans sa partie qui monte : +6 dB), grondement
        # transmis par le sol, arc ; copie (recette ui._copy) : barre 879-895 = données qui passent, texte tapé 882-891,
        # « copie terminée » 895 = claquement électromécanique
        sfx('puissance/charge/montee_puissance_03', 0.95, start=0.8, dur=1.8, fi=0.05, fo=0.35)
        sfx('puissance/grondements/grondement_sol_04', 0.4, start=1.0, dur=1.85, fi=0.35, fo=0.4)
        sfx('puissance/electricite/arc_electrique_02', 0.55, f=D.f + 8, at=M)
        # le compteur du plan 4 est repris : « COPIES 2/8 » bascule en « 3/8 » quand la copie se termine (i = 6 + 2 + 16), en grand,
        # et le losange d'Evan s'allume
        roles17 = [('evan', ''), ('ink', ''), ('ashura', 'copie'), ('luna', 'copie'), ('erzo', ''), ('hanane', ''), ('sasaki', ''), ('darky', '')]
        roles17b = [('evan', 'copie')] + roles17[1:]
        S.scan(53, tint=0.0, copy=dict(label='VITESSE DU PROPRIÉTAIRE', who='evan', t0=6, fill=16, y=0.665),
               wave=False, gauge=False, radar=False, max_s=2.0,
               roles=lambda i: roles17 if i < 24 else (roles17b if i >= 28 or i % 2 == 0 else roles17),
               roles_label=lambda i: 'COPIES 2/8' if i < 24 else 'COPIES 3/8', roles_size=104)
        sfx('tech/glitch/interference_hf_02', 0.22, f=D.f + 8, start=0.15, dur=0.55, fi=0.02, fo=0.15)
        sfx('tech/clavier/clavier_rapide_04', 0.16, f=D.f + 11, start=2.2, dur=0.32, fi=0.01, fo=0.06)
        sfx('puissance/electricite/disjoncteur_02', 0.40, f=D.f + 24)
        yield from D.until(frame=896)
        M.pose('face')                                                    # il relève la tête : ses yeux s'allument
        eps = M.sh.eye_points(M.gk, M.faces, M.air)
        S.eyes(M, 1.0, dur=6, streak=0.6)
        for (ex, ey) in eps:
            D.fx('flare', 12, 'over', x=M.x + M.face * ex, y=M.y + ey, size=70, scheme='red')
        cam.to(14, 'io', cy=cam.cy + 3.0)
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)
        sfx('puissance/electricite/decharge_tesla_02', 0.30, at=M)       # les yeux s'allument (étincelles)

        # -------------------------------------------------------------- 18. GP Evan « …Hein ? »
        yield from plan(18)
        show(E, M)
        E.pose('choque'); E.face = 1; E.x = TOUR_MX - 150; E.y = 0; E.air = False; E.d = 0.0
        S.rim(E, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        z18 = 36.0
        cx, cy = frame_on(E, z18, sx=0.28, eye=0.30)
        cut('18', 'GP', cx, cy, z18, hc=20)
        cam.to(40, 'lin', zmul=1.02)
        yield 1
        sub('evan', '…Hein ?', 'voix/evan_2', f_end=P0[19], x=1420, maxw=1000)
        D.fx('shade', P0[19] - D.f, 'under', y0=0.70, y1=0.95, amt=0.62, color=LIGHT, x0=0.52, x1=0.96)   # fond clair (décor seul) sous le bleu

        # -------------------------------------------------------------- 19. écran partagé : PM nets, inserts des yeux, la vitre se brise
        yield from plan(19)
        show(E, M)
        S.rim(E, **RIM_CHAUD)
        E.noblur = M.noblur = True                                       # le décor file, les persos restent NETS
        E.warp(200, 0); E.face = 1; E.play('sprint', fps=24, loop='loop'); E.air = False
        E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.45; E.trail_step = 1
        M.sx = M.sy = 1.0; M.face = -1; M.pose('fonce_en_vol', k=1); M.air = True; M.warp(TOUR_MX - 4, 12); M.shadow = True; M.d = 0.0
        M.trail_n = 3; M.trail_sil = (40, 30, 225); M.trail_alpha = 0.45; M.trail_step = 1
        zL, zR = 16.0, 15.0
        Lc = D.panel(cx=E.x, z=zL); Rc = D.panel(cx=M.x, z=zR)
        Lc.follow(E, z=zL, sp=0.9, offx=0.0, snap=True); Rc.follow(M, z=zR, sp=0.9, offx=0.0, snap=True)
        D.split_diag(Lc, Rc, ang=7.0, white={0: 1}, show=[[E], [M]])
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=19, sous_plan='19 écran partagé', valeur='PM x2', z=zL))
        t_e19 = D.go(D.move(E, dx=1250, dur=122, e='in'))
        t_m19 = D.go(D.move(M, dx=-1250, dur=122, e='in'))
        D.fx('trail', 122, 'under', attach=E, off=(0, E.mid), len=10, w=8, scheme='blue', alpha=0.75)
        D.fx('trail', 122, 'under', attach=M, off=(0, M.mid * 0.4), len=10, w=8, scheme='red', alpha=0.75)
        S.thrusters(M, 122, power=1.0, size=0.3)
        S.dusty(E, 120, every=3, k='dust_s', back=6)
        D.fx('debris', 30, 'over', x=M.x + 6, y=34, n=18, speed=5.5, ang=170, spread=80, pal='rock')
        D.fx('puff', 22, x=M.x + 4, y=20, kind='dust_l', vx=-1.2, scale=1.1)
        sfx('puissance/debris/eboulis_gravats_01', 0.6, pan=0.55, dur=1.6, fo=0.6)
        sfx('tech/propulseurs/chalumeau_oxy_allumage_01', 0.45, pan=0.6, start=0.25, dur=3.6, fo=0.8, align=False)
        sfx('combat/whoosh/dash_ultra_rapide_05', 0.9, f=P0[19] + 8, pan=-0.6)       # un whoosh à gauche (Evan)…
        sfx('combat/whoosh/dash_ultra_rapide_04', 0.9, f=P0[19] + 14, pan=0.6)       # … un à droite (Metallix)

        def eye_xy(a):
            """position des yeux sur l'image affichée (relative à l'ancre, vers l'avant) : iris verts d'Evan, yeux rouges de
            Metallix (points mesurés du moteur, sinon pixels rouges de la moitié avant de l'image)"""
            fr = a.sh.frame(a.gk, a.faces, a.air); px = fr.rgba.astype(int); k_ = a.sh.scale
            if a is M:
                eps_ = a.sh.eye_points(a.gk, a.faces, a.air)
                if eps_: return sum(p[0] for p in eps_) / len(eps_), sum(p[1] for p in eps_) / len(eps_)
                m_ = (px[..., 3] > 0) & (px[..., 0] > 170) & (px[..., 1] < 90) & (px[..., 2] < 90)
                m_[:, :int(fr.w * 0.7)] = False
            else:
                m_ = (px[..., 3] > 0) & (px[..., 1] > 120) & (px[..., 1] > px[..., 2] + 40) & (px[..., 1] > px[..., 0] + 40)
            ys_, xs_ = np.where(m_)
            if len(xs_) == 0: return 3.0, a.sh.stand_h * 0.7
            return (xs_.mean() - fr.ax) * k_, (fr.ay - ys_.mean()) * k_

        def eyes_on(cam_, a, z_):
            """recadre une case sur les yeux du perso (insert TGP), en le suivant"""
            ex_, ey_ = eye_xy(a)
            cam_.follow(a, z=z_, sp=1.0, sz=1.0, offx=a.face * ex_, offy=a.y + ey_ - cam_.cyg(z_) - 0.9 * a.y, snap=True)
        yield 34                                                         # 998
        eyes_on(Lc, E, 58.0)                                             # insert : les yeux d'Evan
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.5, pan=-0.45)
        yield 12
        Lc.follow(E, z=zL, sp=0.9, sz=0.14, offx=0.0, offy=0.0, snap=True)
        eyes_on(Rc, M, 52.0)                                             # insert : les yeux de Metallix
        S.eyes(M, 1.0, dur=3, streak=0.8)
        sfx('puissance/electricite/decharge_tesla_01', 0.35, pan=0.5)    # ses yeux s'allument (étincelle réelle)
        yield 12
        Rc.follow(M, z=zR, sp=0.9, sz=0.14, offx=0.0, offy=0.0, snap=True)
        yield from D.until(frame=1050)
        # les deux foncent vers le trait : chaque perso glisse vers la diagonale, les cases glissent l'une vers l'autre
        Lc.to(32, 'io', offx=-9.0); Rc.to(32, 'io', offx=9.0)
        D.go(D.split_set(32, push=0.6, e='io'))
        sfx('combat/whoosh/whoosh_lourd_01', 0.8, f=1076, pan=0.0, tag='sc')   # ils se croisent : la musique leur laisse la place
        yield from D.until(frame=1084)
        # ils se rejoignent sur le trait : la vitre se brise AU POINT DE CROISEMENT (juste avant le contact du plan 20)
        xt_, xb_ = D._split_line(D.split2)
        D.split_break(dur=9, crack=2, power=1.4, at=((xt_ + xb_) / 2 + (xb_ - xt_) * 0.06, H * 0.56))
        sfx('puissance/verre/vitre_brisee_01', 1.0, f=1084)
        sfx('puissance/verre/eclats_retombent_02', 0.5, f=1098)

        # -------------------------------------------------------------- 20a. PM : le combo de Metallix (SES coups), genou
        yield from plan(20)
        set_view('cour')
        D.panels.clear()
        t_e19.alive = False; t_m19.alive = False                          # les courses de l'écran partagé s'arrêtent à la coupe
        show(E, M, L, A, K, DK)                                          # TOUTE la bande reste à sa place dans la cour
        K.pose('sonne_etoiles'); K.face = 1; K.x = x_end; K.y = 0; K.d = 0.0; K.air = False
        DK.pose('poings_leves_dents_serrees'); DK.face = 1; DK.x = X_DARKY; DK.d = D_DARKY
        E.noblur = M.noblur = False
        F20 = [int(round(tf(t))) for t in (42.133, 42.498, 42.864)]      # 1096, 1107, 1118 : temps 115, 116 (fort), 117 : accents
        XE0 = 10.0
        # Evan arrive (sprint qui freine), s'arrête 3 images AVANT l'impact en sursaut, à distance ; Metallix arrive déjà
        # tout près, genou en avant (pas de recouvrement des corps avant l'impact)
        E.face = 1; E.play('sprint', fps=24, loop='loop'); E.warp(XE0 - 22, 0); E.air = False; E.d = 0.0
        path(E, [(D.f, XE0 - 22, 0.0), (F20[0] - 4, XE0, 0.0)], e='out')
        M.pose('fonce_en_vol', k=1); M.face = -1; M.air = True; M.shadow = True; M.d = 0.0
        E_save = (E.x, E.gk)
        E.x = XE0; E.pose('touche_tombe_assis_sonne', k=0)                 # image d'Evan À L'IMPACT (r15_7)
        M.y = 2.0; M.pose('coup_de_genou'); M.air = True
        xm1 = place_contact(M, E, 'coup_de_genou', lo=3, y=2.0, side=1)
        E.x = E_save[0]; E.play('sprint', fps=24, loop='loop')
        M.pose('fonce_en_vol', k=1); M.air = True
        M.warp(xm1 + 34, 7.0)
        path(M, [(D.f, xm1 + 34, 7.0), (F20[0] - 3, xm1 + 9, 3.5), (F20[0], xm1, 2.0)], e='lin')
        M.trail_n = 4; M.trail_sil = (40, 30, 225); M.trail_alpha = 0.55; M.trail_step = 1   # images rémanentes rouges : la vitesse copiée
        z20 = 13.0
        cut('20a', 'PM', (XE0 + xm1) / 2 + 4, cam.cyg(z20) + 7, z20, hc=30, auto_hc=True)
        handheld(P0[21] - D.f, amp=5.0)
        S.thrusters(M, 10, power=1.2, size=0.34)
        sfx('tech/propulseurs/jet_air_comprime_03', 0.4, at=M, dur=0.3, fo=0.12)   # s'arrête avant le genou
        yield from D.until(frame=F20[0] - 5)
        keep_clear(M, E, 4)                                              # le genou ne touche Evan qu'À l'image d'impact
        yield 1
        E.pose('sursaut'); E.x = XE0                                       # il pile, surpris
        yield 1
        M.pose('coup_de_genou'); M.air = True                             # 3 images avant : le genou monte
        sfx('combat/whoosh/whoosh_lourd_02', 0.35, f=F20[0] - 2, at=M)
        yield from D.until(frame=F20[0])
        E.pose('touche_tombe_assis_sonne', k=0); E.x = XE0; E.y = 0; E.air = False
        M.x = xm1; M.y = 2.0
        hx, hy = contact(M, E, 'coup_de_genou', 3, 'red', ang=180, label='genou dans le ventre (contact mesuré sur r15_7)')
        tint(E, 'qWrq')
        D.fx('smear', 5, 'over', x=M.x - 3, y=hy, r=12, w=5, a0=-30, a1=40, scheme='red', face=-1)
        sfx('combat/coups/coup_poing_lourd_06', 0.95, at=E, imp=True)
        sfx('combat/coups/coup_ventre_02', 0.8, at=E, imp=True)
        sfx('combat/metal/metal_sourd_07', 0.6, at=E, imp=True)          # le genou est en métal : un médium naturel (pas d'égalisation forcée)
        freeze(3)
        yield 3
        # Evan recule d'abord (28 unités, 6 images) ; Metallix se pose en garde ; puis SON élan (direct_en_fente r2_16 -> r2_17
        # -> r5_0) depuis la bonne distance, sans jamais entrer dans Evan
        XE1 = XE0 - 28.0
        D.go(D.move(E, x=XE1, dur=6, e='out3'))                          # le coup le REPOUSSE : il glisse sur le gravier
        dust(XE0 - 4, 0, 'skid', vx=-0.6, layer='under', dur=12)
        S.dusty(E, 6, every=2, k='skid', back=-4)
        M.trail_n = 0
        cam.to(10, 'io', cx=cam.cx - 7.0)                                # la caméra le suit à peine : on le voit reculer
        D.go(D.move(M, y=0.0, dur=2, e='in'))
        yield 2
        M.pose('garde'); M.air = False; M.y = 0.0
        ex0 = E.x; E.x = XE1
        xm2 = place_contact(M, E, 'direct_en_fente', lo=3, y=0.0, side=1)
        E.x = ex0
        yield from D.until(frame=F20[1] - 5)
        frames_at(M, 'direct_en_fente', [(D.f, 0), (D.f + 2, 1), (F20[1], 2)])
        D.go(D.move(M, x=xm2, dur=5, e='in'))                            # il AVANCE dans la foulée
        keep_clear(M, E, 4)
        yield from D.until(frame=F20[1])
        # -------------------------------------------------------------- 20b. GP x2 + image blanche : direct
        M.x = xm2; E.x = XE1
        cut('20b', 'GP', (E.x + M.x) / 2 - 2, E.y + 17, 26.0, hc=18)
        white(1)
        hx, hy = contact(M, E, 'direct_en_fente', 3, 'red', ang=180, label='direct (élan de direct_en_fente, sans fente qui entre dans Evan)')
        tint(E, 'qrrq')                                                  # l'image blanche plein écran fait déjà le flash
        sfx('combat/coups/coup_poing_lourd_07', 0.95, at=E, imp=True)
        sfx('combat/metal/metal_masse_01', 0.7, at=E, imp=True)
        freeze(3)
        yield 3
        XE2 = XE1 - 28.0
        D.go(D.move(E, x=XE2, dur=6, e='out3'))                          # repoussé encore ; Metallix le poursuit
        dust(XE1 - 4, 0, 'skid', vx=-0.6, layer='under', dur=12)
        S.dusty(E, 6, every=2, k='skid', back=-4)
        cam.to(8, 'io', cx=XE2 + 0.21 * W / 26.0)                        # Evan au tiers gauche ; Metallix rentre par la droite
        ex0 = E.x; E.x = XE2
        xm3 = place_contact(M, E, 'second_direct', lo=3, y=0.0, side=1)
        xm3_pre = place_contact(M, E, 'direct_en_fente', lo=1, y=0.0, side=1)     # où le bras avant (r5_0) toucherait déjà
        M.pose('direct_en_fente', k=2)
        E.x = ex0
        x_glide = max(xm3, xm3_pre + 1.5) if M.face < 0 else min(xm3, xm3_pre - 1.5)
        yield from D.until(frame=F20[2] - 5)
        D.go(D.move(M, x=x_glide, dur=4, e='in'))                         # la fente glisse (bras avant tendu, sans toucher), puis l'autre bras
        keep_clear(M, E, 4)
        yield from D.until(frame=F20[2])
        # -------------------------------------------------------------- 20c. TGP + noir et blanc (cadrés large) : le direct final
        M.pose('second_direct', k=1); M.x = xm3
        E.x = XE2
        cut('20c', 'TGP', (E.x + M.x) / 2 - 3, E.y + 20, 42.0, hc=14)
        hx, hy = contact(M, E, 'second_direct', 4, 'red', ang=180, label="direct final : Evan s'envole")
        nb_frames(hx, hy, 180, wide=((E.x + M.x) / 2, cam.cyg(14.0) + 6, 14.0, 30.0))
        tint(E, 'qWWrq')
        D.fx('smear', 6, 'over', x=M.x - 4, y=hy, r=14, w=6, a0=-25, a1=35, scheme='red', face=-1)
        D.fx('debris', 30, 'over', x=E.x, y=4, n=14, speed=0.05 * U(), ang=160, spread=50, pal='rock', g=0.004 * U())
        cam.shake(20, 15)
        sfx('combat/coups/coup_tres_lourd_kungfu_01', 1.0, at=E, imp=True)
        sfx('combat/coups/coup_poing_tres_lourd_04', 0.85, at=E, imp=True)
        sfx('combat/metal/metal_masse_04', 0.6, at=E, imp=True)
        sfx('puissance/grondements/tremblement_01', 0.55, start=3.0, dur=1.0, fi=0.02, fo=0.7, align=False, imp=True)
        freeze(7)
        yield 7
        # projection : vol à l'horizontale (projete_culbute r15_12, jamais tête en bas), puis il retombe sur les fesses
        # (r15_8 -> r15_11), glisse, reste assis
        M.trail_n = 0
        x0 = E.x
        E.play('projete_culbute', fps=0, loop='once', air=True)
        arc_path(E, D.f, D.f + 10, (x0, 6.0), (x0 - 56, -4.0), 8.0, e='out')
        sfx('combat/whoosh/whoosh_lourd_01', 0.45, at=E)
        yield 2
        # -------------------------------------------------------------- 20d. PM -> PE : recul qui accompagne l'envol
        cut('20d', 'PM -> PE', E.x - 12, cam.cyg(12.0) + 7, 12.0, hc=30, auto_hc=True)
        cam.to(14, 'out', z=6.6, cx=x0 - 50, cy=cam.cyg(6.6) + 6)
        E.trail_n = 3; E.trail_sil = (250, 250, 255); E.trail_alpha = 0.3; E.trail_step = 1
        yield 8
        E.trail_n = 0
        E.y = 0.0; E.air = False
        frames_at(E, 'touche_tombe_assis_sonne', [(D.f, 1), (D.f + 3, 2), (D.f + 6, 3), (D.f + 10, 4)])
        D.go(D.move(E, dx=-20, dur=12, e='out3'))
        S.dusty(E, 10, every=2, k='skid', back=-2)
        decal('cour', 'sillon', E.x, 0, -24)
        sfx('combat/chutes/chute_corps_sol_04', 0.5, at=E)
        sfx('combat/chutes/glissade_terre_03', 0.4, f=D.f + 2, at=E)
        # Metallix ne se pose pas : après son dernier direct il S'ÉLÈVE en vol stationnaire (propulseurs), d'un corps, sans
        # sortir du cadre, et domine la cour ; le plan 21 reprend du même x et de la même hauteur
        M.pose('vol'); M.face = -1; M.air = True
        S.thrusters(M, P0[21] - D.f + 2, power=0.9, size=0.34)
        t_m20 = path(M, [(D.f, M.x, M.y), (D.f + 22, M.x + 2.0, 24.0), (P0[21], M.x + 4.0, 30.0)], e='out')
        dust(M.x, 0, 'dust_m', vx=0.0, layer='under', dur=16)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.22, start=0.4, dur=0.9, fi=0.05, fo=0.3, align=False, at=M)
        yield 4
        yield 10
        E.pose('etourdi_etoiles')                                         # image fixe (assis, sonné, étoiles), tourné vers la droite
        yield 2
        X_EV_SOL = E.x
        X_MET_POSE = X_EV_SOL + 110.0                                     # il se posera à DROITE d'Evan, tourné vers lui
        TL['geographie_fin'] = dict(evan_assis_x=round(X_EV_SOL, 1), metallix_pose_x=round(X_MET_POSE, 1), erzo_x=round(x_end, 1),
                                    ashura=(X_ASH, D_ASH), luna=(X_LUNA, D_LUNA), darky=(X_DARKY, D_DARKY))

        # -------------------------------------------------------------- 21. PE de groupe en plongée : il se pose à droite d'Evan
        yield from plan(21)
        t_m20.alive = False
        set_view('plongee')
        show(E, K, M, L, A, DK)
        E.pose('etourdi_etoiles'); E.face = 1; E.x = X_EV_SOL; E.y = 0; E.d = 0.0
        K.pose('sonne_etoiles'); K.face = 1; K.x = x_end; K.y = 0
        A.pose('a_terre_sur_le_dos'); A.face = 1; A.x = X_ASH; A.d = D_ASH
        L.pose('a_plat_ventre', k=2); L.face = -1; L.x = X_LUNA; L.d = D_LUNA
        DK.pose('surprise_main_tendue'); DK.face = 1; DK.x = X_DARKY; DK.d = D_DARKY
        M.pose('vol'); M.face = -1; M.air = True; M.d = 0.0                # même x, même hauteur qu'à la fin du plan 20
        M.shadow = dict(flat=0.55, amt=2.0)                              # vue d'en haut : ombre ronde et nette, qui grandit en approchant
        m21 = (M.x, M.y)
        cxg = (x_end + X_MET_POSE) / 2 - 22
        z21 = 5.2
        cut('21', 'PE plongée', cxg, de.cy_plongee(z21, 0.70), z21, hc=560)
        cam.to(60, 'io', hc_base=470, cy=de.cy_plongee(5.6, 0.74), z=5.6, cx=cxg + 4)
        path(M, [(D.f, m21[0], m21[1]), (D.f + 50, X_MET_POSE, 0.0)], e='io')    # il descend à droite d'Evan
        S.thrusters(M, 52, power=1.0)
        de.feuilles(D, 60, X_MET_POSE, 4, 0, n=18, souffle=2.6, vent=0.15, chute=0.18, etendue=(70, 8, 110), vue='plongee', delay=20)
        # plan calme (au moins 4 LU sous le combo du plan 20) : le souffle des propulseurs s'éteint quand il se pose (1244)
        sfx('puissance/vent/souffle_propulseur_01', 0.15, dur=(50 - 1) / FPS, fi=0.3, fo=0.6, at=M)
        sfx('puissance/grondements/grondement_fond_01', 0.15, dur=2.0, fi=0.4, fo=0.8, align=False)
        sfx('ambiance/papier/feuilles_qui_volent_02', 0.30, start=1.0, dur=2.0, fi=0.2, fo=0.6)
        yield 50
        M.play('se_pose', fps=6, loop='once', air=False); M.y = 0
        dust(M.x + 6, 0, 'dust_m', vx=0.6, dur=16); dust(M.x - 6, 0, 'dust_m', flip=True, vx=-0.6, dur=16)
        sfx('combat/pas/atterrissage_beton_02', 0.35, f=D.f + 1, at=M)       # le posé : vrai choc, sur la poussière (plan large, calme)
        sfx('tech/pas_robot/pas_metal_beton_05', 0.30, f=D.f + 1, at=M)

        # -------------------------------------------------------------- 22. GP contre-plongée « Merci pour la vitesse. »
        yield from plan(22)
        set_view('cour')
        show(M)
        M.pose('face_tete_haute'); M.face = 1; M.x = X_MET_POSE; M.y = 0; M.air = False; M.sx = M.sy = 1.0; M.shadow = True
        S.rim(M, '#cfe6ff', amt=0.9, light=(0.0, 1.0), width=1, halo=0.45)
        S.core(M, 0.95, dur=2)
        S.core_pulse(M, n=2, period=40, peak=1.0, base=0.75)             # le noyau pulse (les copies qui tournent)
        S.eyes(M, 0.8, dur=2)
        # CONTRE-PLONGÉE : caméra sous le noyau, horizon SOUS le cadre (le sol disparaît), il domine le haut de l'image ;
        # menton levé (face_tete_haute), ciel et haut de la tour derrière lui ; poussée +9 % et roulis qui se redresse
        z22 = 38.0
        cut('22', 'GP contre-plongée', M.x + 1.0, 25.0, z22, hc=-6.0, roll=5.0)
        cam.to(84, 'io', z=41.5, cy=26.0, roll=2.0)
        sfx('puissance/electricite/bourdonnement_ht_03', 0.12, dur=2.6, fi=0.3, fo=0.8, at=M)   # ronronnement du noyau (transformateur réel), bas
        yield 10
        sub('metallix', 'Merci pour la vitesse.', 'assets/sfx/voix/metallix/metallix_grave_02.wav', f_end=P0[23], yc=940)

        # -------------------------------------------------------------- 23. GP Ink dans l'encadrement de la fenêtre brisée de #général
        yield from plan(23)
        set_view('facade')
        show(I)
        I.x = -4.0; I.y = 0.0; I.face = 1; I.shadow = False; I.d = 0.0
        I.pose('reflexion_de_face')                                       # yeux ouverts, main au menton : il analyse
        S.rim(I, '#ffd9a0', amt=0.5, light=(0.0, 1.0), width=1, halo=0.25, keep_outline=True)   # lumière chaude de la classe derrière lui
        z23 = 11.0
        cut('23a', 'PM (la fenêtre)', 30.0, 32.0, z23, hc=28)             # 12 images : l'encadrement, les éclats ET « #général » entière
        cam.to(12, 'io', zmul=1.06, cx=26.0)
        de.premier_plan(D, 12, 'facade', 'crepuscule', objets=[('cartable', 0.07, 0.62, False, 1.03), ('eclats', 0.42, 0.74, False, 1.0),
                                                               ('pile', 0.93, 0.6, True, 1.04)],
                        mise_au_point=('avant', 0, 1, 9))                 # net sur les éclats du premier plan, puis sur Ink
        yield 12
        # -------------------------------------------------------------- 23b. GP d'Ink (au départ de la réplique) : visage au tiers haut
        z23b = 60.0                                                      # sprite trapu (grosse tête) : z 60 = tête et main au menton plein cadre
        cx23, cy23 = frame_on(I, z23b, sx=0.36, eye=0.40, eye_k=0.50)    # ses yeux (à mi-hauteur du sprite) vers le tiers haut
        cut('23b', 'GP', cx23, cy23, z23b, hc=24)
        S.rim(I, '#ffd9a0', amt=0.35, light=(0.0, 1.0), width=1, halo=0.06, keep_outline=True)   # en GP : pas de halo qui ramollit les pixels
        D.post['bloom_gain'] = 0.15                                      # Ink est blanc : le bloom le rendrait flou
        cam.to(74, 'lin', zmul=1.04)                                     # poussée lente (+0,05 %/image)
        de.premier_plan(D, 74, 'facade', 'crepuscule', objets=[('eclats', 0.80, 0.70, False, 1.02)])   # bords de l'encadrement + éclats en amorce floue
        sub('ink', 'Il copie ce qui le touche. Un par un.', 'voix/raven_1', f_end=P0[24], x=1390, maxw=1000)
        D.fx('shade', P0[24] - D.f, 'under', y0=0.62, y1=0.92, amt=0.72, x0=0.48, x1=0.98)   # la classe (décor seul) s'assombrit sous le texte clair
        yield 26
        ex_i, ey_i = eye_of(I)                                           # iris ambrés mesurés sur l'image affichée
        D.fx('flare', 34, 'over', x=ex_i, y=ey_i, size=40, scheme='cyan')   # reflet cyan DANS l'œil
        sfx('ambiance/papier/page_tournee_02', 0.25)

        D.post.pop('bloom_gain', None)
        # -------------------------------------------------------------- 24. TGP Evan, ramassé tête basse : il regarde Metallix
        # (même planche qu'au plan 11 : evan r0_21 « accroupi, tête vers le sol » ; evan_alt r51_12 n'avait ni le même dessin ni le
        # bon sens). Tourné vers la DROITE = vers Metallix. Feuilles qui passent au premier plan + lente translation latérale.
        yield from plan(24)
        set_view('cour')
        show(E)
        E.x = X_EV_SOL; E.y = 0; E.face = 1; E.d = 0.0; E.air = False; E.pose('accroupi')
        S.rim(E, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        z24 = 30.0
        bx0, bx1, by0, by1 = bbox(E)
        cx = E.x - (0.34 - 0.5) * W / z24
        cy = by1 - (540 - 70) / z24                                       # le haut de la tête à 70 px du bord : le corps au-dessus du texte
        cut('24', 'TGP', cx, cy, z24, hc=14)
        cam.to(88, 'lin', z=z24 * 1.04, cx=cx + 3.0)                     # poussée lente + translation latérale
        de.feuilles(D, 88, E.x + 26, 22, -70, n=4, souffle=0.25, vent=-0.45, chute=0.10, etendue=(40, 16, 30), taille=1.3)   # au premier plan, flou
        de.feuilles(D, 88, E.x + 10, 8, 30, n=5, souffle=0.2, vent=-0.2, chute=0.08, etendue=(60, 10, 40), taille=0.9)       # derrière lui
        yield 2
        sub('evan', 'Putain… elle est solide, la boîte de conserve.', 'voix/evan_1', f_end=P0[25])   # 2 lignes pleine largeur, sous ses pieds
        D.fx('shade', P0[25] - D.f, 'under', y0=0.68, y1=0.96, amt=0.5, color=LIGHT)   # le décor seul (jamais le sprite)

        # -------------------------------------------------------------- 25a. PE de groupe : il lève la main, la lance en sort
        yield from plan(25)
        show(E, K, M, L, A, DK)
        S.rim(E, **RIM_CHAUD)
        S.rim(M, '#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
        M.pose('neutre'); M.face = -1; M.x = X_MET_POSE; M.y = 0; M.sx = M.sy = 1.0; M.air = False; M.d = 0.0; M.shadow = True
        S.core(M, 0.8, dur=1); S.eyes(M, 0.7, dur=1)
        E.pose('accroupi'); E.x = X_EV_SOL; E.face = 1; E.d = 0.0
        K.pose('sonne_etoiles'); K.x = x_end
        z25 = 6.0
        cut('25a', 'PE de groupe', (x_end + X_MET_POSE) / 2 - 18, cam.cyg(z25) + 4, z25, hc=34, auto_hc=True)
        cam.to(22, 'lin', zmul=1.03)
        de.premier_plan(D, 22, 'cour', 'crepuscule', objets=[('pile', 0.04, 0.62, False, 1.08)])
        yield 6
        M.play('leve_la_main', fps=8, loop='once')
        sfx('tech/servos/servo_gros_90deg_a', 0.45, at=M)
        yield 6
        M.pose('leve_la_main', k=1)
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        tx_, ty_ = E.x, E.y + 10.0                                        # elle visera Evan (la bande derrière lui)
        ang_aim = math.degrees(math.atan2(ty_ - (M.y + lh + 4), tx_ - (M.x + M.face * lr)))
        f_sp = D.f                                                       # 1524
        SP_FORM, SP_TURN = 22, (44, 56)                                  # formée en ≈ 0,75 s ; elle pivote vers Evan à 1568-1580
        spear1 = D.fx('spear_px', F_NOIR - D.f, 'over', attach=M, off=(lr - 1.0, lh + 1.0), ang=90.0, ang_to=ang_aim, turn=SP_TURN,
                      len=28.0, w=2.0, form=SP_FORM, px=M.sh.scale, scheme='chaos', glow=1.0,
                      palm=(M.x + M.face * lr, M.y + lh))                 # elle SORT de la paume (talon dans la main)
        spear1['keep'] = True

        def spear_ang(age):
            if age <= SP_TURN[0]: return 90.0
            return 90.0 + (ang_aim - 90.0) * ease(min(1.0, (age - SP_TURN[0]) / (SP_TURN[1] - SP_TURN[0])), 'io')

        def spear_life():
            """énergie copiée sur Ashura : lueur qui pulse, éclairs rouges et NOIRS qui claquent (2 images allumés, 2 éteints,
            ref §7.1), étincelles qui tombent ; tant qu'elle existe (jusqu'à la coupe au noir)"""
            i = 0
            while D.f < F_NOIR:
                age = D.f - spear1['t0']
                if age >= SP_FORM * 0.4:
                    spear1['p']['glow'] = 0.9 + 0.5 * (0.5 + 0.5 * math.sin(age * 0.8))
                    if i % 4 == 0:
                        a_ = math.radians(spear_ang(age)); s_ = max(1.0, M.sx)
                        bx_ = spear1['p'].get('x', M.x); by_ = spear1['p'].get('y', M.y)
                        for k_, (u_, sch_) in enumerate(((0.35 + 0.1 * (i % 3), 'red'), (0.7 - 0.08 * (i % 2), ((10, 0, 20), (30, 0, 90), (60, 20, 200))))):
                            px_ = (M.x + M.face * spear1['off'][0]) + math.cos(a_) * 28.0 * u_ * s_
                            py_ = (M.y + spear1['off'][1]) + math.sin(a_) * 28.0 * u_ * s_
                            D.fx('bolt', 2, 'over', x=px_, y=py_, r=4.5 * s_, n=3, scheme=sch_, alpha=0.95)
                    if i % 3 == 1:
                        a_ = math.radians(spear_ang(age)); u_ = 0.3 + 0.5 * ((i * 37) % 11) / 11.0
                        D.fx('sparks', 8, 'over', x=(M.x + M.face * spear1['off'][0]) + math.cos(a_) * 28.0 * u_ * M.sx,
                             y=(M.y + spear1['off'][1]) + math.sin(a_) * 28.0 * u_ * M.sx, n=3, speed=0.006 * U(), ang=-90,
                             spread=70, scheme='red', g=0.0012 * U())
                i += 1
                yield 1
        now(spear_life(), 'fx')
        sfx('puissance/charge/montee_puissance_07', 0.55, dur=2.6, fi=0.1, fo=0.4)
        sfx('puissance/electricite/arc_continu_01', 0.3, f=D.f + 10, dur=3.2, fi=0.3, fo=0.5)
        # -------------------------------------------------------------- 25b. VRAI GP de la main : la lance se forme (pixels aspirés)
        yield from D.until(frame=1534)
        palm = (M.x + M.face * lr, M.y + lh)
        z25b = 30.0
        cut('25b', 'GP main + lance', palm[0] - 3, palm[1] + 0.32 * H / z25b, z25b, hc=14, keep=(spear1,))
        cam.to(32, 'lin', zmul=1.05)
        emitter(20, 3, lambda i: cam.shake(5 + i * 0.25, 4))             # la formation fait trembler l'image (léger, croissant)
        # -------------------------------------------------------------- 25b2. PM à deux, caméra basse : il abaisse la lance vers Evan
        yield from D.until(frame=1566)
        M.pose('main_tendue_tete_basse')                                 # il baisse la tête : il vise Evan, à terre
        lr2, lh2 = M.sh.lead_point(M.gk, M.faces, M.air)
        spear1['off'] = (lr2 - 1.0, lh2 + 1.0)                           # la lance suit la main
        spear1['p']['palm'] = (M.x + M.face * lr2, M.y + lh2)
        z25b2 = 11.0
        cut('25b2', 'PM à deux (caméra basse)', (E.x + M.x) / 2 + 14, cam.cyg(z25b2) + 5, z25b2, hc=12, keep=(spear1,))
        cam.to(40, 'io', zmul=1.12, cx=(E.x + M.x) / 2 + 20)              # poussée sur la menace
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)
        # -------------------------------------------------------------- 25c. par-dessus l'épaule d'Evan (amorce floue au premier plan)
        yield from D.until(frame=1606)
        E.d = -44.0                                                      # la caméra passe derrière Evan : il est au premier plan
        show(E, K, M, L, A, DK)
        z25c = 10.0
        cut('25c', 'PM amorce (par-dessus Evan)', (E.x + M.x) / 2 + 5, cam.cyg(z25c) + 10, z25c, hc=26, keep=(spear1,))
        cam.to(22, 'lin', zmul=1.03)
        sfx('puissance/electricite/gresillement_01', 0.3, dur=1.2, fo=0.3)
        # -------------------------------------------------------------- 25d. (MÊME PLAN) sur le temps fort, il fonce sur Evan, lance en avant
        F25 = int(round(tf(59.878)))                                     # 1628 : accent (temps fort 164)
        yield from D.until(frame=F25)
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=25, sous_plan='25d (sans coupe : suite du 25c)',
                                 valeur='PM -> TGP', z=round(cam.z, 2), coupe=False))
        CUT[0] = '25d'
        M.pose('face_vol_griffes'); M.face = -1; M.air = True; M.y = 6.0; M.d = 0.0; M.noblur = True   # pixels nets
        M.persp = True                                                   # il grandit parce qu'il fonce vers nous (pas un écart d'échelle)
        lr3, lh3 = M.sh.lead_point(M.gk, M.faces, M.air)                # la griffe côté Evan tient la lance
        eps = M.sh.eye_points(M.gk, M.faces, M.air)
        ex = sum(p[0] for p in eps) / len(eps); ey = sum(p[1] for p in eps) / len(eps)
        S.eyes(M, 1.0, dur=4, streak=1.0)
        S.core(M, 1.0, dur=4)
        S.thrusters(M, F_NOIR - D.f, power=1.4, size=0.4)
        n25 = F_NOIR - D.f
        glow_ = D.fx('orb', n25 + 1, 'under', attach=M, off=(0.0, 16.0), r=10.0, scheme='fire', alpha=0.55)   # lueur des propulseurs DERRIÈRE lui
        D.fx('lines_r', n25, 'under', sx=W / 2, sy=H * 0.45, n=60, inner=0.30, alpha=0.55, fadein=3)          # vitesse sur le décor, derrière lui
        # la ruée monte puis s'efface juste AVANT la coupe (1647-1648) : l'accent de la musique et le boum sourd qui roule
        # (1650) ponctuent seuls la coupe au noir, puis résonnent 0,7 s dans le carton
        sfx('tech/propulseurs/reacteur_decollage_01', 0.45, start=0.3, dur=0.64, fi=0.3, fo=0.12, align=False)
        sfx('combat/whoosh/dash_ultra_rapide_03', 0.5, f=F_NOIR - 8, dur=0.18, fo=0.08)
        sfx('combat/whoosh/whoosh_lourd_01', 0.8, f=F_NOIR - 3, dur=0.27, fo=0.07)
        sfx('puissance/explosions/explosion_lointaine_01', 0.9, f=F_NOIR, dur=0.93, fo=0.55, tag='apres_noir')    # le corps grave de l'accent ; il roule seul dans le carton
        de_ = abs(eps[0][0] - eps[1][0]) if len(eps) > 1 else 4.0
        z0d = cam.z * cam.zmul
        s_end = min(9.0, 0.62 * W / ((de_ + 3.0) * z0d * 1.25))           # ses yeux rouges remplissent le haut de l'écran
        sx0, sy0 = Cam(*cam.tup()).w2s(M.x + M.face * ex, M.y + ey)
        cam.free(); cam.tw.clear(); cam.z = z0d; cam.zmul = 1.0
        cxd = cam.cx; cyd = cam.cy
        # la lance reste dans SA MAIN, pointée sur Evan (au premier plan, en bas à gauche), et grandit avec lui
        ce_ = Cam(*cam.tup())
        from engine.render import depth_cam as _dc
        ce2, _ = _dc(ce_, E.d, D.bg)
        ex_s, ey_s = ce2.w2s(E.x, E.y + 14.0)

        def dash():
            for i in range(1, n25 + 1):
                u = i / n25
                s = 1.0 + (s_end - 1.0) * ease(u, 'in3')                  # IL grandit (il fonce vers nous) ; le décor bouge à peine
                M.sx = M.sy = s
                zc = z0d * (1.0 + 0.20 * ease(u, 'io'))
                cam.z = zc
                tsx = sx0 + (W / 2 - sx0) * ease(u, 'io'); tsy = sy0 + (H * 0.40 - sy0) * ease(u, 'io')
                wx = cxd + (tsx - W / 2) / zc; wy = cyd - (tsy - H / 2) / zc
                M.x = wx - M.face * ex * s; M.y = wy - ey * s
                glow_['p']['r'] = 10.0 * s
                glow_['off'] = (0.0, 16.0 * s)
                spear1['off'] = ((lr3 - 1.0) * s, (lh3 + 1.0) * s)
                spear1['p']['px'] = M.sh.scale * s
                hx_, hy_ = Cam(cxd, cyd, zc, 0.0, cam.hc).w2s(M.x + M.face * (lr3 - 1.0) * s, M.y + (lh3 + 1.0) * s)
                a_ = math.degrees(math.atan2(-(ey_s - hy_), ex_s - hx_))  # vers la tête d'Evan, à l'écran
                spear1['p']['ang'] = spear1['p']['ang_to'] = a_
                spear1['p'].pop('palm', None)
                if i % 3 == 0: cam.shake(3 + 8 * u, 4)
                yield 1
        now(dash(), 'fx')

        # -------------------------------------------------------------- 26. carton (coupe au noir sur l'accent)
        yield from plan(26)
        D.bg = dict(kind='void', top='#000000', bottom='#000000')
        D.decals = ()
        D.post.pop('grade', None)
        for a in ALL: a.visible = False
        M.sx = M.sy = 1.0; M.persp = False
        D.post.pop('hud', None)
        cut('26', 'carton', 0, 0, 4)
        D.fx('streak', N - F_NOIR, 'top', x=-215.0, y=16.0, x2=215.0, y2=16.0, w=9.0, scheme='red', alpha=0.55)   # trait rouge : l'écho des yeux
        D.ui('big_text', N - F_NOIR, text='LE GRAND RAID', y=H * 0.44, size=170, font='anton', fill='#f6f2f4', stroke=8,
             stroke_fill='#3a0006', mode='plain', fin=1, fout=1, spacing=6)
        D.ui('big_text', N - F_NOIR, text="scène d'essai", y=H * 0.60, size=58, font='montm', fill='#cfc8cc', stroke=0,
             stroke_fill='#000000', mode='plain', fin=1, fout=1)
        yield N

    D.run(main())
    TL['avertissements'] += [w.strip() for w in D.warnings]
    # garde-fou : aucune image « à éviter » du catalogue (tête en bas, perso invisible…) à l'écran, même dans une animation
    from engine.sprites import sheet as _sheet
    seen = {}
    for fr_ in D.frames:
        for a in fr_['actors']:
            why = _sheet(a['sheet']).cat.avoid.get(a['gk'])
            if why is not None: seen.setdefault((a['sheet'], a['gk'], why), []).append(fr_['f'])
    for (sh_, gk_, why), fs in sorted(seen.items()):
        msg = f'[garde-fou à éviter] {sh_}.{gk_} ({why}) affichée aux images {fs[:8]}{"…" if len(fs) > 8 else ""}'
        print('  ' + msg); TL['avertissements'].append(msg)
    # garde-fou CORPS QUI SE RENTRENT DEDANS : hors des images de contact (±2), deux combattants à la même profondeur ne doivent
    # pas se recouvrir de plus de 12 px (mesuré sur les images réellement affichées)
    from types import SimpleNamespace as _NS
    imp_f = [i['image'] for i in TL['impacts']]
    pairs = (('evan', 'metallix'), ('erzo', 'metallix'))
    worst = {}
    for fr_ in D.frames:
        if fr_.get('impact') or fr_.get('split'): continue
        ac = {a['sheet']: a for a in fr_['actors']}
        for (pa, pb) in pairs:
            if pa not in ac or pb not in ac or any(-2 <= fr_['f'] - fi <= 9 for fi in imp_f): continue   # contact + arrêt sur image
            a1, b1 = ac[pa], ac[pb]
            if abs(a1.get('d', 0.0) - b1.get('d', 0.0)) > 5: continue
            A_ = _NS(sh=_sheet(pa), x=a1['x'], y=a1['y'], face=a1['face']); B_ = _NS(sh=_sheet(pb), x=b1['x'], y=b1['y'], face=b1['face'],
                                                                                  gk=b1['gk'], faces=b1['faces'], air=b1['air'])
            if a1.get('sx', 1.0) != 1.0 or b1.get('sx', 1.0) != 1.0: continue
            n_ = S.contact_px(A_, a1['gk'], a1['faces'], a1['air'], B_)
            if n_ > 12: worst.setdefault((pa, pb), []).append((fr_['f'], n_))
    for (pa, pb), lst in worst.items():
        msg = f'[garde-fou corps] {pa}/{pb} se recouvrent hors contact : ' + ', '.join(f'{f_}:{n_}px' for f_, n_ in lst[:12])
        print('  ' + msg); TL['avertissements'].append(msg)
    # garde-fou PREMIER CONTACT : sur les 3 images qui précèdent chaque impact, l'attaquant ne touche pas encore sa cible
    # (contact_px = 0) : le coup touche pour la première fois À l'image d'impact
    fr_by = {fr_['f']: fr_ for fr_ in D.frames}
    for imp in TL['impacts']:
        bad = []
        for f_ in range(imp['image'] - 3, imp['image']):
            fr_ = fr_by.get(f_)
            if fr_ is None or fr_.get('impact') or fr_.get('split'): continue
            ac = {a['sheet']: a for a in fr_['actors']}
            pa, pb = imp['attaquant'], imp['cible']
            if pa not in ac or pb not in ac: continue
            a1, b1 = ac[pa], ac[pb]
            A_ = _NS(sh=_sheet(pa), x=a1['x'], y=a1['y'], face=a1['face'])
            B_ = _NS(sh=_sheet(pb), x=b1['x'], y=b1['y'], face=b1['face'], gk=b1['gk'], faces=b1['faces'], air=b1['air'])
            n_ = S.contact_px(A_, a1['gk'], a1['faces'], a1['air'], B_)
            if n_ > 0: bad.append((f_, n_))
        imp['contact_avant_px'] = [n_ for _, n_ in bad]
        if bad:
            msg = (f"[garde-fou premier contact] impact {imp['image']} ({imp['attaquant']} -> {imp['cible']}) : déjà en contact avant "
                   + ', '.join(f'{f_}:{n_}px' for f_, n_ in bad))
            print('  ' + msg); TL['avertissements'].append(msg)
    # garde-fou GÉOGRAPHIE : dans un plan large ou moyen de la cour (vues cour / plongée, z < 16, hors scanner), tout perso de la
    # bande dont la place (plan-masque) tombe dans le cadre doit être dessiné (sinon il « disparaît » d'un plan à l'autre)
    from engine import render as _render
    geo = TL.get('geographie_fin', {})
    homes = [('luna', X_LUNA, D_LUNA, 0), ('ashura', X_ASH, D_ASH, 0), ('darky', X_DARKY, D_DARKY, 0)]
    if geo.get('erzo_x') is not None: homes.append(('erzo', geo['erzo_x'], 0.0, GEO.get('erzo_au_pilier', 10 ** 9)))
    missing = {}
    for fr_ in D.frames:
        bg_ = fr_.get('bg', {}); var = str(bg_.get('variant', ''))
        if fr_.get('impact') or fr_.get('split') or fr_['f'] >= F_NOIR: continue
        if not (var.startswith('ecole.cour') or var.startswith('ecole.plongee')): continue
        if (fr_.get('post') or {}).get('hud'): continue
        c_ = Cam(*fr_['cam'])
        if c_.z >= 16.0: continue
        drawn = {a['sheet'] for a in fr_['actors']}
        for (nm_, hx_, hd_, f_from) in homes:
            if fr_['f'] < f_from or nm_ in drawn: continue
            ca_, _ = _render.depth_cam(c_, hd_, bg_)
            sh_ = _sheet(nm_)
            x0_, y0_ = ca_.w2s(hx_ - sh_.stand_w * 0.5, 0.0); x1_, y1_ = ca_.w2s(hx_ + sh_.stand_w * 0.5, sh_.stand_h * 0.6)
            if max(x0_, x1_) > 0 and min(x0_, x1_) < W and max(y0_, y1_) > 0 and min(y0_, y1_) < H:
                missing.setdefault(nm_, []).append(fr_['f'])
    for nm_, fs in missing.items():
        msg = f'[garde-fou géographie] {nm_} devrait être dans le cadre (plan-masque) mais n\'est pas dessiné : images {fs[:6]}{"…" if len(fs) > 6 else ""} ({len(fs)} images)'
        print('  ' + msg); TL['avertissements'].append(msg)
    return D


# ------------------------------------------------------------------------------------------- son
def decode_music():
    os.makedirs(WORK, exist_ok=True)
    wav = os.path.join(WORK, 'orbital_colossus_48k.wav')
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', MUSIC, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', wav], check=True)
    return wav


def env_db(keys, n, sr):
    """enveloppe de gain (linéaire) à partir de points (image, dB) interpolés en dB"""
    t = np.arange(n) / sr * FPS
    fs = [k[0] for k in keys]; dbs = [k[1] for k in keys]
    return (10 ** (np.interp(t, fs, dbs) / 20.0)).astype(np.float32)


def rms50_db(x, a=0, b=None):
    """crête de la RMS glissante sur 50 ms (dB), sur l'intervalle d'échantillons [a, b)"""
    import numpy as _np
    seg = x[a:b]
    if seg.ndim == 2: seg = (seg ** 2).mean(1)
    else: seg = seg ** 2
    w = int(0.05 * 48000)
    if len(seg) < w: return -120.0
    c = _np.convolve(seg, _np.ones(w, _np.float32) / w, mode='valid')
    return 10 * math.log10(max(float(c.max()), 1e-12))


# --- cibles du mixage (tour 3 du son), mesurées sur le MIX FINAL (après le limiteur), pas sur les bus
# coups : « sonie 100 ms » = sonie K-pondérée (BS.1770) sur 100 ms, maximum des fenêtres centrées de l'image -0,5 à +8 du contact.
# Le niveau d'un coup vient de son ÉMERGENCE (lit plus bas avant lui) et non d'un bus poussé dans le compresseur : le
# pré-mixage des coups retire 6 dB au plus (écrêteur doux : 1,5 dB au plus) et les p4 gardent un facteur de crête >= 12 dB.
HIT_TARGET = {2: -14.5, 3: -12.5, 4: -10.5}   # visées (plafonnées par le pré-mixage et la crête des p4 : voir rapport)
SND_POWER = {640: 3, 651: 3, 662: 4}          # puissance SONORE de la rafale d'Evan (l'image garde ses effets p2 / p2 / p3)
EMERGE_DB = {2: 3.0, 3: 4.0, 4: 5.0}          # coup >= max 100 ms du LIT de [f-30, f-3] + marge ; le lit exclut les coups précédents
                                              # du même enchaînement ([g-1, g+9] pour un coup g < f)
CREST_P4_MIN = 12.0                           # facteur de crête 100 ms (crête / RMS, de f-0,5 à f+2,5) des p4 dans le mix final
PRE_MAX_DB, CLIP_MAX_DB = 6.0, 1.5            # réduction maximale du compresseur du bus des coups / de son écrêteur doux
VOICE_DB = -18.5             # crête RMS 50 ms des petites voix (médiane des répliques normales) ; répliques criées + CRI_DB
CRI_DB = 2.0
VOICE_OVER_MUSIC = 8.0       # voix >= musique + 8 dB (RMS 50 ms dans 300-3400 Hz, pendant la petite voix)
VOICE_OVER_FX = 6.0          # voix >= bruitages + 6 dB dans 300-3400 Hz
MUSIC_DUCK_VOICE = -12.0     # la musique baisse sous les petites voix SEULEMENT (de -60 ms avant l'attaque à +250 ms après la fin)
FX_DUCK_VOICE = -10.0        # les bruitages hors coups baissent aussi sous les petites voix (pas, souffles, réacteurs, queues)
VOICE_SPECIAL = {            # répliques traitées à part (clé : image de la réplique)
    538: dict(duck=-5.0, anticip=None, over_music_band=6.0,
              note="relance du morceau à la coupe 536 : la musique ne baisse que de 5 dB, à partir de l'attaque réelle de la "
                   "voix (pas d'anticipation) ; voix >= musique + 6 dB dans 300-3400 Hz"),
}
SC_DEPTH = -6.0              # side-chain : la musique baisse de 6 dB au plus sous les ATTAQUES des coups seulement
SC_FX_DEPTH = -4.0           # les autres bruitages (pas, souffles, glissades…) baissent aussi de 4 dB sous ces attaques
SC_KEY_S, SC_HOLD_S, SC_REL_S = 0.12, 0.07, 0.20   # clé = 120 premières ms de chaque coup ; maintien 70 ms ; relâchement 200 ms (en dB)
HIT_COMP = dict(thr_db=-4.0, ratio=2.0, rel=0.008, clip_db=0.0)   # pré-mixage du bus des coups (seuils relatifs au plafond) :
                             # relâchement 8 ms : il ne rabote que la pointe de l'attaque, jamais le corps du coup
FX_COMP = dict(thr_db=-12.0, ratio=2.5, rel=0.08, clip_db=-5.0)   # pré-mixage des AUTRES bruitages : toujours sous les coups
GUARD_LU = 1.0               # hors coups p4 : aucune fenêtre de 400 ms au-dessus du coup p4 le plus fort moins 1 LU
FINAL_OVER_DB = 3.0          # accent final (1649-1651) >= max 100 ms du plan 25 (1512-1647) + 3 dB ; limiteur < 1 dB à 1650
DIALOGUE_GAP_DB = 1.0        # plans de dialogue : max 100 ms (musique + bruitages) <= coup p3 le plus faible - 1 dB
TAIL_KEYS = ('grondements/tremblement', 'puissance/debris/')   # queues des coups : hors pré-mixage des coups et hors side-chain,
                                                               # baissées sous les petites voix
PLANS_DIALOGUE = (2, 3, 10, 11, 16, 18, 22, 23, 24)
PLANS_DIALOGUE_CALMES = (2, 3, 10, 18, 22, 23, 24)
PLANS_COMBAT = (5, 6, 8, 9, 12, 13, 15, 19, 20)

# pondération K (UIT-R BS.1770-4) à 48 kHz : plateau aigu + passe-haut « RLB »
_K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
_K2 = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])


def kweight(x):
    from scipy.signal import lfilter
    return lfilter(*_K2, lfilter(*_K1, x, axis=0), axis=0)


def loud_series(xk, win_s, sr=48000, hop_s=0.01):
    """sonie K glissante (LUFS) d'un signal DÉJÀ K-pondéré : fenêtre win_s, pas hop_s -> (centres en s, LUFS)"""
    ms = (xk.astype(np.float64) ** 2).sum(1) if xk.ndim == 2 else xk.astype(np.float64) ** 2
    c = np.concatenate([[0.0], np.cumsum(ms)])
    w = int(win_s * sr); h = int(hop_s * sr)
    st = np.arange(0, max(1, len(ms) - w + 1), h)
    m = (c[st + w] - c[st]) / w
    return (st + w / 2) / sr, -0.691 + 10 * np.log10(np.maximum(m, 1e-12))


def rms_series_db(x, win_s=0.05, sr=48000, hop_s=0.005):
    ms = (x.astype(np.float64) ** 2).mean(1) if x.ndim == 2 else x.astype(np.float64) ** 2
    c = np.concatenate([[0.0], np.cumsum(ms)])
    w = int(win_s * sr); h = int(hop_s * sr)
    st = np.arange(0, max(1, len(ms) - w + 1), h)
    return (st + w / 2) / sr, 10 * np.log10(np.maximum((c[st + w] - c[st]) / w, 1e-12))


def win_max(ts, vals, t0, t1):
    k = (ts >= t0) & (ts <= t1)
    return float(vals[k].max()) if k.any() else -120.0


def peak_gain(pk, thr, ratio, rel, sr=48000, look=0.002, dec=16):
    """gain (linéaire, par échantillon) d'un compresseur/limiteur de crête à anticipation : attaque = anticipation, relâchement
    exponentiel ; ratio=inf -> limiteur"""
    from scipy.ndimage import maximum_filter1d
    L = max(1, int(look * sr))
    pm = maximum_filter1d(pk, size=2 * L + 1, mode='nearest')
    over = np.maximum(pm / thr, 1.0)
    need = over ** (-(1.0 - 1.0 / ratio)) if np.isfinite(ratio) else 1.0 / over
    m = len(need) // dec * dec
    nd = np.concatenate([need[:m].reshape(-1, dec).min(1), [need[m:].min()] if m < len(need) else []])
    gd = np.empty_like(nd); a = 1.0
    rr = math.exp(-dec / (rel * sr))
    for i, v in enumerate(nd):
        a = 1 - (1 - a) * rr
        if v < a: a = v
        gd[i] = a
    g = np.repeat(gd, dec)[:len(need)]
    k = max(1, L // 2)
    return smooth(g, k)


def smooth(g, k):
    """moyenne glissante de k échantillons, bords prolongés (pas de chute vers 0 aux extrémités)"""
    if k <= 1: return g.astype(np.float32)
    gp = np.pad(g, (k, k), mode='edge')
    return np.convolve(gp, np.ones(k) / k, mode='same')[k:-k].astype(np.float32)


def true_peak_env(y, os_=4, pad=256):
    """crête réelle (sur-échantillonnage x4) ramenée à chaque échantillon : le limiteur tient la crête APRÈS reconstruction"""
    from scipy.signal import resample_poly
    n = len(y)
    yp = np.vstack([np.zeros((pad, y.shape[1]), y.dtype), y, np.zeros((pad, y.shape[1]), y.dtype)])   # pas d'effet de bord
    up = np.abs(resample_poly(yp, os_, 1, axis=0)).max(1)[pad * os_:(pad + n) * os_]
    if len(up) < n * os_: up = np.concatenate([up, np.zeros(n * os_ - len(up))])
    return np.maximum(up.reshape(n, os_).max(1), np.abs(y).max(1))


def soft_clip(x, c, knee=0.7):
    """écrêteur doux : linéaire jusqu'à knee*c, puis courbe tanh qui tend vers c (aucune crête au-dessus de c)"""
    a = np.abs(x); t = knee * c
    y = x.copy()
    o = a > t
    y[o] = np.sign(x[o]) * (t + (c - t) * np.tanh((a[o] - t) / (c - t)))
    return y


def render_event(e, n, hp=None):
    """un évènement audio -> (premier échantillon, bloc stéréo float32) ; même lecture que engine/audio.mix (panoramique à
    puissance constante, start/dur/fondus) ; hp = filtre passe-haut (sos) appliqué au bloc"""
    from engine import audio
    from scipy.signal import sosfiltfilt
    p = audio.resolve(e['name'])
    if p is None: return None
    x = audio.load(p, e.get('rate', 1.0))
    st = int(e.get('start', 0.0) * audio.SR)
    if st: x = x[st:]
    if 'dur' in e: x = x[:int(e['dur'] * audio.SR)]
    x = x.copy()
    m = len(x)
    if m == 0: return None
    fi = int(e.get('fi', 0.0) * audio.SR); fo = int(e.get('fo', 0.0) * audio.SR)
    if fi > 0: x[:min(fi, m)] *= np.linspace(0, 1, min(fi, m), dtype=np.float32)[:, None]
    if fo > 0: x[max(0, m - fo):] *= np.linspace(1, 0, min(fo, m), dtype=np.float32)[:, None]
    elif m > 400: x[-400:] *= np.linspace(1, 0, 400, dtype=np.float32)[:, None]
    pan = e.get('pan', 0.0); v = e.get('vol', 1.0)
    th = (pan + 1) * math.pi / 4
    gl, gr = math.cos(th) * 1.414 * v, math.sin(th) * 1.414 * v
    s0 = int(round(e['f'] / float(FPS) * audio.SR))
    if s0 >= n or s0 < 0: return None
    m = min(m, n - s0)
    mono = x[:m].mean(1)
    out = np.empty((m, 2), np.float32)
    out[:, 0] = mono * gl * 0.5 + x[:m, 0] * gl * 0.5
    out[:, 1] = mono * gr * 0.5 + x[:m, 1] * gr * 0.5
    if hp is not None and m > 30: out = sosfiltfilt(hp, out, axis=0).astype(np.float32)
    audio.USED.add(os.path.relpath(p, paths.ROOT))
    return s0, out


def bus_of(events, n, hp=None):
    b = np.zeros((n, 2), np.float32)
    for e in events:
        r = render_event(e, n, hp)
        if r is None: continue
        s0, x = r
        b[s0:s0 + len(x)] += x
    return b


def shape(n, pts):
    """forme (0..1) définie par des points (échantillon, valeur) interpolés linéairement, 0 en dehors"""
    s = np.zeros(n, np.float32)
    a, b = max(0, int(pts[0][0])), min(n, int(pts[-1][0]) + 1)
    if b > a:
        s[a:b] = np.interp(np.arange(a, b), [float(p[0]) for p in pts], [float(p[1]) for p in pts])
    return s


def voice_span(x, sr=48000):
    """attaque réelle (première fenêtre de 5 ms au-dessus de la crête - 25 dB) et fin (dernière au-dessus de crête - 30 dB)"""
    v = (np.abs(x).max(1) if x.ndim == 2 else np.abs(x)).astype(np.float64)
    w5 = int(0.005 * sr)
    e = np.convolve(v ** 2, np.ones(w5) / w5, 'same')
    pk = float(e.max())
    if pk <= 0: return 0, len(v)
    on = int(np.argmax(e > pk * 10 ** (-25 / 10)))
    end = int(np.nonzero(e > pk * 1e-3)[0].max())
    return on, max(end, on + w5)


def music_keys():
    """automatisation de la musique (image, dB) : la mise en scène du découpage. Lit -4 dB dans les passages d'action sans coup
    (5, 12-15a, 19, 25) : les coups ressortent par émergence ; aucun creux sous la rafale (13) ; le plan 10 retient son
    souffle (-12) pour que la relance (536) parte vraiment ; crescendo avec la ruée (25d), accent final +1 dB, puis l'enveloppe
    tombe AVANT la note suivante du morceau (1660)."""
    return [(0, -40), (8, -16), (75, -7), (150, -5), (246, -5), (252, -4),     # 1-4 : intro grave ; 5 : la course (lit -4)
            (300, -4), (304, 0), (322, 0), (330, -3), (400, -3), (404, -1),   # 6 : le coup ouvre la musique ; 7-8 : tension ; 9
            (466, -1), (476, -12), (534, -12), (536, 0),                        # 10 : la musique retient son souffle ; 11 : relance
            (544, 0), (556, -3), (592, -3), (598, -4),                         # 11 après la voix ; 12-15a : lit -4 continu
            (686, -4), (692, -8), (716, -8), (724, -4),                          # 14 : la respiration (la musique seule, plus bas)
            (749, -4), (760, -3), (780, -3), (782, -26), (790, -26), (800, -3), # 15b-c ; 0,3 s de quasi-silence après le mur
            (808, -3), (864, -3), (868, -2), (918, -2),                         # 16 : le cri de Darky ; 17 : la charge du noyau
            (922, -6), (960, -6), (966, -4),                                    # 18 : « …Hein ? » ; 19 : l'écran partagé (lit -4)
            (1084, -4), (1088, -2), (1126, -2), (1132, 0), (1190, 0),           # 20 : le combo, puis l'envol
            (1198, -6), (1216, -12), (1254, -14), (1330, -13), (1338, -12),     # 21-22 : la musique se retire
            (1410, -4), (1420, -4), (1428, -6), (1508, -6), (1516, -4),         # 23-24 ; 25 : lit -4 (la lance, le contrechamp)
            (1628, -4), (F_NOIR - 1, -1.0), (F_NOIR, 1.0),                      # 25d : crescendo avec la ruée, accent +1 dB
            (F_NOIR + 4, 1.0), (F_NOIR + 9, -40.0), (F_NOIR + 12, -90.0), (N, -90)]


def sc_gain_db(key, n, thr, sr=48000):
    """side-chain (dB, <= 0) : baisse pleine dès que la clé dépasse thr ; maintien SC_HOLD_S, relâchement exponentiel EN dB
    (constante SC_REL_S : de -6 à -3 dB en 0,14 s)"""
    from scipy.ndimage import maximum_filter1d
    wn = int(0.004 * sr)
    env = np.abs(key).max(1); pad = (-len(env)) % wn
    e2 = np.pad(env, (0, pad)).reshape(-1, wn).max(1)
    hold = max(1, int(round(SC_HOLD_S * sr / wn)))
    e2 = maximum_filter1d(e2, size=hold, origin=(hold - 1) // 2)          # maintien CAUSAL (fenêtre [i-hold+1, i])
    tgt = SC_DEPTH * np.clip(e2 / thr, 0, 1)
    out = np.empty_like(tgt); a = 0.0; rr = math.exp(-wn / (SC_REL_S * sr))
    for i, v in enumerate(tgt):
        a = v if v < a else v + (a - v) * rr
        out[i] = a
    return smooth(np.repeat(out, wn)[:n], int(0.004 * sr))


def frame_rms_db(x, f0, f1, sr=48000):
    """RMS (dB) d'un signal stéréo sur les images [f0, f1)"""
    a, b = int(f0 / FPS * sr), int(f1 / FPS * sr)
    seg = x[a:b].astype(np.float64)
    return 10 * math.log10(float((seg ** 2).mean()) + 1e-15) if len(seg) else -150.0


def crest100_db(x, f, sr=48000):
    """facteur de crête (crête / RMS, dB) sur les 100 ms qui commencent une demi-image avant le contact"""
    a = int((f - 0.5) / FPS * sr); seg = x[a:a + int(0.1 * sr)].astype(np.float64)
    return 20 * math.log10(float(np.abs(seg).max()) + 1e-12) - 10 * math.log10(float((seg ** 2).mean()) + 1e-15)


def hit_checks(x, imp_rows, sr=48000):
    """mesures des coups sur un mix stéréo (wav ou AAC décodé) : sonie 100 ms, lit de la seconde qui précède (sans / avec les
    coups précédents), émergence, facteur de crête ; + accent final, carton, RMS des plans 12b / 13 / 14"""
    ko = kweight(x); ts, L = loud_series(ko, 0.1)
    fs = [r['image'] for r in imp_rows]
    res = []
    for r in imp_rows:
        f_ = r['image']; p_ = r['puissance_son']
        Lh = win_max(ts, L, (f_ - 0.5) / FPS, (f_ + 8) / FPS)
        m = (ts >= (f_ - 30) / FPS) & (ts <= (f_ - 3) / FPS)
        mb = m.copy()
        for g_ in fs:
            if g_ < f_: mb &= ~((ts >= (g_ - 1) / FPS) & (ts <= (g_ + 9) / FPS))
        bed = float(L[mb].max()) if mb.any() else -120.0
        raw = float(L[m].max()) if m.any() else -120.0
        res.append(dict(image=f_, puissance_son=p_, sonie_100ms=round(Lh, 1), lit_max_100ms=round(bed, 1),
                        emergence_db=round(Lh - bed, 1), marge_visee_db=EMERGE_DB[p_], ok=bool(Lh - bed >= EMERGE_DB[p_] - 0.05),
                        lit_avec_coups_precedents_100ms=round(raw, 1), emergence_avec_coups_precedents_db=round(Lh - raw, 1),
                        facteur_de_crete_db=round(crest100_db(x, f_, sr), 1)))
    La = win_max(ts, L, (F_NOIR - 1) / FPS, (F_NOIR + 1) / FPS)
    L25 = win_max(ts, L, P0[25] / FPS, (F_NOIR - 3) / FPS)
    fin = dict(accent_1649_1651_100ms=round(La, 1), plan25_max_100ms=round(L25, 1), ecart_db=round(La - L25, 1),
               ok=bool(La - L25 >= FINAL_OVER_DB - 0.05))
    fr = [frame_rms_db(x, f_, f_ + 1, sr) for f_ in range(F_NOIR + 4, N)]
    rises = [round(fr[i + 1] - min(fr[:i + 1]), 2) for i in range(len(fr) - 1)]
    carton = dict(hausse_max_db=round(max(rises), 2), image=F_NOIR + 5 + int(np.argmax(rises)), ok=bool(max(rises) <= 1.0),
                  rms_par_image_db=[round(v, 1) for v in fr])
    r12, r13, r14 = frame_rms_db(x, 612, 628, sr), frame_rms_db(x, 634, 670, sr), frame_rms_db(x, 698, 712, sr)
    rafale = dict(rms_12b_612_628=round(r12, 1), rms_13_634_670=round(r13, 1), rms_14_698_712=round(r14, 1),
                  ok=bool(r13 >= r12 + 1.0 and r13 >= r14 + 3.0))
    return dict(coups=res, coup_final=fin, carton=carton, rafale=rafale)


def mix_audio(pk, out_wav, ceil_db=-2.0, lufs=-15.0, parts=False):
    """Mixage de la scène. Bus : petites voix (une par réplique), coups (couches TRANSITOIRES de chaque impact), queues des coups
    (grondements, gravats), grands whooshs ('sc'), autres bruitages, sons lointains ('loin'), après la coupe au noir
    ('apres_noir'), musique (un seul passage continu).
      1. coups : chaque coup mis à sa sonie visée (puissance SONORE), plafonnée : pré-mixage <= 6 dB (compresseur 2:1 dès
         -4 dB sous le plafond), écrêteur doux <= 1,5 dB, facteur de crête des p4 >= 12 dB dans le mix final ;
      2. émergence : le « lit » (musique + bruitages, jamais les voix) est baissé localement là où il dépasse, dans la seconde
         qui précède un coup, le niveau du coup moins 3 / 4 / 5 dB (p2 / p3 / p4) ; même règle avant l'accent final (+3 dB) ;
      3. musique : automatisée (music_keys), baissée de 6 dB sous les 120 premières ms de chaque coup seulement (side-chain,
         maintien 70 ms, relâchement 200 ms), de 12 dB sous les petites voix seulement (5 dB sous la relance, image 538) ;
      4. bruitages hors coups et queues des coups baissés de 10 dB sous les petites voix ; voix >= musique + 8 dB et
         >= bruitages + 6 dB (300-3400 Hz) ;
      5. sonie intégrée -> lufs, limiteur de crête RÉELLE (x4) au plafond ceil_db ; garde-fous : 400 ms hors coups p4,
         plans de dialogue sous les coups p3 ; carton : décroissance sans remontée."""
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    from engine import audio
    import pyloudnorm as pyln
    SR = audio.SR
    d = pickle.load(open(pk, 'rb'))
    n = int(round(N / FPS * SR))
    ev = d['audio']
    T = np.arange(n) / SR * FPS                                   # image de chaque échantillon
    voices = [e for e in ev if e['name'].startswith('voix/') or '/voix/' in e['name']]
    rest = [e for e in ev if e not in voices]
    imps, tails, far, scw, an, others = {}, {}, [], [], [], []
    for e in rest:
        if e.get('imp') is not None:
            (tails if any(t_ in e['name'] for t_ in TAIL_KEYS) else imps).setdefault(tuple(e['imp']), []).append(e)
        elif e.get('tag') == 'loin': far.append(e)
        elif e.get('tag') == 'sc': scw.append(e)
        elif e.get('tag') == 'apres_noir': an.append(e)
        else: others.append(e)
    hp = butter(4, 40, 'high', fs=SR, output='sos')            # infrasons : inaudibles, ils mangent la marge
    lp_far = butter(4, 2000, 'low', fs=SR, output='sos')
    bp_v = butter(4, [300, 3400], 'band', fs=SR, output='sos')
    hp300 = butter(4, 300, 'high', fs=SR, output='sos')
    # --- enveloppes de mise en scène : coupe nette des effets à la coupe au noir (30 ms) ; plan 15 : 0,3 s de quasi-silence
    cut = int(F_NOIR / FPS * SR)
    fade = np.ones(n, np.float32); k_ = int(0.03 * SR)
    fade[cut:cut + k_] = np.linspace(1, 0, k_); fade[cut + k_:] = 0
    fx_env = (fade * env_db([(0, 0), (781, 0), (783, -16), (790, -16), (795, 0), (N, 0)], n, SR))[:, None]
    # --- bus
    bus_o = bus_of(others, n, hp) * fx_env
    bus_far = (sosfiltfilt(lp_far, bus_of(far, n, hp), axis=0).astype(np.float32) * fx_env) if far else np.zeros((n, 2), np.float32)
    bus_sc = bus_of(scw, n, hp) * fx_env
    bus_an = bus_of(an, n, hp)
    keys = sorted(imps)
    imp_f = {k: TL['impacts'][k[0]]['image'] for k in keys}
    spow = {k: SND_POWER.get(imp_f[k], k[1]) for k in keys}
    for k in keys: TL['impacts'][k[0]]['puissance_son'] = spow[k]
    bus_i = {k: bus_of(imps[k], n, hp) * fx_env for k in keys}
    bus_t = {k: (bus_of(tails[k], n, hp) * fx_env) if k in tails else None for k in keys}
    # chaque coup en deux bandes complémentaires (grave < 300 Hz / médium-aigu) : grave et médium réglés séparément, pour que
    # la puissance s'entende aussi bien sur des enceintes que sur un téléphone
    lp300 = butter(4, 300, 'low', fs=SR, output='sos')
    bus_lo = {k: sosfiltfilt(lp300, bus_i[k], axis=0).astype(np.float32) for k in keys}
    bus_hi = {k: bus_i[k] - bus_lo[k] for k in keys}
    # --- petites voix : une par réplique (gain propre) ; attaque et fin RÉELLES mesurées sur le son
    rep_by_f = {int(round(r['image'])): r for r in TL['repliques']}
    vinfo = []
    for e in voices:
        if '/voix/metallix/' in e['name']: e = dict(e, vol=e['vol'] * 0.7)   # enregistrements plus forts que les petites voix du pack
        if not audio.resolve(e['name']): continue
        b_ = bus_of([e], n)
        s0 = int(round(e['f'] / FPS * SR))
        on, end = voice_span(b_[s0:min(n, s0 + 3 * SR)], SR)
        fi_ = int(round(e['f']))
        r = rep_by_f.get(fi_, {})
        vinfo.append(dict(ev=e, bus=b_, a=s0 + on, b=s0 + end, cri=(r.get('position') == 'cri'), perso=r.get('perso', '?'),
                          texte=r.get('texte', ''), adj=1.0, image=fi_, spec=VOICE_SPECIAL.get(fi_, {})))
    # fenêtres des petites voix -> baisse de la musique (12 dB ; 5 dB sous la relance) et des bruitages hors coups (10 dB)
    duck_m_db = np.zeros(n, np.float32); duck_fx_db = np.zeros(n, np.float32)
    for v in vinfo:
        sp = v['spec']
        if sp.get('anticip', 0.06) is None:                       # la baisse commence à l'attaque réelle de la voix
            t0, t1 = v['a'], v['a'] + int(0.04 * SR)
        else:
            t1 = v['a'] - int(sp.get('anticip', 0.06) * SR); t0 = t1 - int(0.04 * SR)
        t2 = v['b'] + int(0.22 * SR); t3 = t2 + int(0.06 * SR)
        shp = shape(n, [(t0, 0), (t1, 1), (t2, 1), (t3, 0)])
        v['fenetre'] = (t0, t3)
        duck_m_db = np.minimum(duck_m_db, sp.get('duck', MUSIC_DUCK_VOICE) * shp)
        duck_fx_db = np.minimum(duck_fx_db, FX_DUCK_VOICE * shp)
    duck_m = (10 ** (duck_m_db / 20.0)).astype(np.float32)
    duck_fx1 = (10 ** (duck_fx_db / 20.0)).astype(np.float32)
    duck_fx = duck_fx1[:, None]
    # --- musique : un seul passage continu du morceau (MO -> MO + 55 s), automatisée
    x, sr = sf.read(decode_music(), dtype='float32', always_2d=True)
    s0 = int(round(MO * SR))
    mus_raw = x[s0:s0 + n]
    if len(mus_raw) < n: mus_raw = np.vstack([mus_raw, np.zeros((n - len(mus_raw), 2), np.float32)])
    mus = sosfiltfilt(butter(2, 35, 'high', fs=SR, output='sos'), mus_raw, axis=0).astype(np.float32)   # 20-35 Hz : marge pour les coups
    low = sosfiltfilt(butter(4, 380, 'low', fs=SR, output='sos'), mus, axis=0).astype(np.float32)
    # intro grave : filtre qui s'ouvre (plans 1-4), la musique retient son souffle (plan 10), quasi-silence (plan 15),
    # elle se retire (plans 21-23) puis remonte
    lp_keys = [(0, 1.0), (150, 0.85), (210, 0.55), (252, 0.0), (469, 0.0), (476, 0.8), (535, 0.8), (536, 0.0),
               (781, 0.0), (783, 0.9), (792, 0.9), (800, 0.0), (1194, 0.0), (1236, 0.6), (1338, 0.6), (1410, 0.0)]
    w = np.interp(T, [k[0] for k in lp_keys], [k[1] for k in lp_keys]).astype(np.float32)[:, None]
    bed = mus * (1 - w) + low * w * 1.25
    mk = music_keys()
    assert all(b_[0] > a_[0] for a_, b_ in zip(mk, mk[1:])), 'music_keys : images non croissantes'
    g_mus = env_db(mk, n, SR)
    A_MUS = 0.52
    # --- clé du side-chain : les 120 premières ms de chaque coup (couches transitoires) + le sommet des 2 grands whooshs
    gate = np.zeros(n, np.float32)
    for k in keys:
        a_ = int((imp_f[k] - 1) / FPS * SR); b_ = int(imp_f[k] / FPS * SR + SC_KEY_S * SR)
        gate = np.maximum(gate, shape(n, [(a_, 0), (a_ + 96, 1), (b_, 1), (b_ + 96, 0)]))
    gate_w = np.zeros(n, np.float32)
    for e in scw:
        ce = CAT_SFX.get(e['name'], {})
        tpk = (e['f'] + float(ce.get('impact_s') or 0.0) * FPS) / FPS
        a_ = int((tpk - 0.06) * SR); b_ = int((tpk + 0.06) * SR)
        gate_w = np.maximum(gate_w, shape(n, [(a_, 0), (a_ + 96, 1), (b_, 1), (b_ + 96, 0)]))

    meter = pyln.Meter(SR)
    ceil = 10 ** (ceil_db / 20.0)
    thr_h = ceil * 10 ** (HIT_COMP['thr_db'] / 20.0)
    clip_h = ceil * 10 ** (HIT_COMP['clip_db'] / 20.0)
    G = 1.0
    gi = {k: 1.0 for k in keys}                                    # gain du coup (grave)
    gt = {k: 1.0 for k in keys}                                    # rapport médium / grave du coup (±9 dB au plus)
    gv = 1.0
    att = np.zeros(n, np.float32)                                  # baisses LOCALES du lit (dB) : émergence, garde-fous
    acc = {'db': 0.0, 'an': 1.0}                                   # correction de l'accent final (dB) si le limiteur le rabote ;
                                                                   # gain du boum sourd (tenu 2 dB sous l'accent de la musique)
    p4_f = [imp_f[k] for k in keys if spow[k] == 4]
    hist = []

    def hit_diag(r):
        """par coup : réduction du compresseur et de l'écrêteur du pré-mixage, facteur de crête dans le mix final"""
        dg = {}
        for k in keys:
            f_ = imp_f[k]; a_ = max(0, int((f_ - 2) / FPS * SR)); b_ = min(n, int((f_ + 10) / FPS * SR))
            Hs = np.abs(r['Hg'][a_:b_]).max(1); Hc_ = np.abs(r['H'][a_:b_]).max(1)
            sig = np.abs(r['Hraw'][a_:b_]).max(1) > 0.02 * ceil
            comp = -20 * math.log10(max(float(r['gh'][a_:b_][sig].min()) if sig.any() else 1.0, 1e-6))
            big = Hs > 0.5 * clip_h
            clipr = -20 * math.log10(max(float((Hc_[big] / Hs[big]).min()) if big.any() else 1.0, 1e-6))
            lim = -20 * math.log10(max(float(r['gl'][a_:b_].min()), 1e-6))
            dg[k] = dict(comp=comp, clip=clipr, lim=lim, crest=crest100_db(r['out'], f_, SR))
        return dg

    def assemble():
        attl = (10 ** (att / 20.0)).astype(np.float32)
        Hraw = sum(gi[k] * (bus_lo[k] + gt[k] * bus_hi[k]) for k in keys) * G if keys else np.zeros((n, 2), np.float32)
        gh = peak_gain(np.abs(Hraw).max(1), thr_h, HIT_COMP['ratio'], HIT_COMP['rel'], look=0.001)
        Hg = Hraw * gh[:, None]
        Hc = soft_clip(Hg, clip_h)
        SCs = G * bus_sc * duck_fx
        sc_db = sc_gain_db(Hc * gate[:, None] + SCs * gate_w[:, None], n, 0.25 * ceil, SR)
        sc = (10 ** (sc_db / 20.0)).astype(np.float32)
        sc_fx = (10 ** (sc_db * (SC_FX_DEPTH / SC_DEPTH) / 20.0)).astype(np.float32)
        ae = env_db([(0, 0), (F_NOIR - 1, 0), (F_NOIR, acc['db']), (F_NOIR + 9, acc['db']), (F_NOIR + 10, 0), (N, 0)], n, SR)
        music = G * A_MUS * bed * (g_mus * ae * duck_m * sc * attl)[:, None]
        AN = G * acc['an'] * bus_an * ae[:, None]
        TLs = sum(gi[k] * bus_t[k] for k in keys if bus_t[k] is not None) * G if any(bus_t[k] is not None for k in keys) else 0.0
        fx_raw = (G * (bus_o + bus_far) * (duck_fx1 * sc_fx * attl)[:, None] + TLs * (duck_fx1 * attl)[:, None]
                  + SCs * attl[:, None] + AN)
        gf = peak_gain(np.abs(fx_raw).max(1), ceil * 10 ** (FX_COMP['thr_db'] / 20.0), FX_COMP['ratio'], FX_COMP['rel'], look=0.001)
        fxo = soft_clip(fx_raw * gf[:, None], ceil * 10 ** (FX_COMP['clip_db'] / 20.0))
        V = np.zeros((n, 2), np.float32)
        for v in vinfo: V += v['bus'] * (G * gv * v['adj'] * (10 ** (CRI_DB / 20) if v['cri'] else 1.0))
        pre = music + fxo + Hc + V
        gl = peak_gain(true_peak_env(pre), ceil, np.inf, 0.15, look=0.005, dec=32)
        out = (pre * gl[:, None]).astype(np.float32)
        return dict(out=out, pre=pre, H=Hc, Hg=Hg, Hraw=Hraw, gh=gh, gl=gl, gf=gf, music=music, fxo=fxo, V=V, AN=AN, sc=sc,
                    sc_db=sc_db, attl=attl, duck_fx1=duck_fx1, sc_fx=sc_fx)

    def patch(gdb, t, half, depth):
        a_ = max(0, int((t - half) * SR)); b_ = min(n, int((t + half) * SR))
        if b_ > a_: gdb[a_:b_] = np.minimum(gdb[a_:b_], depth)

    N_IT = 24
    ATT_MAX = {'coups': -8.0, 'garde': -3.0}                       # baisses locales du lit : au plus 8 dB avant un coup, 3 dB pour le garde-fou
    att_c = np.zeros(n, np.float32); att_g = np.zeros(n, np.float32)
    for it in range(N_IT):
        r = assemble()
        out = r['out']
        Li = meter.integrated_loudness(out.astype(np.float64))
        G *= 10 ** ((lufs - Li) / 20.0)
        ok = abs(lufs - Li) < 0.05
        ko = kweight(out)
        ts100, L100 = loud_series(ko, 0.1)
        ts3, R3 = loud_series(kweight(sosfiltfilt(hp300, out, axis=0)), 0.1)
        dg = hit_diag(r)
        err, capped = [], []
        mu = 0.7 if it < 8 else 0.45                               # pas amorti en fin de convergence
        Lh = {}
        for k in keys:
            f_ = imp_f[k]; tgt = HIT_TARGET[spow[k]]
            Lh[k] = win_max(ts100, L100, (f_ - 0.5) / FPS, (f_ + 8) / FPS)
            eK = tgt - Lh[k]
            e3 = (tgt - 1.0) - win_max(ts3, R3, (f_ - 0.5) / FPS, (f_ + 8) / FPS)
            # plafonds : pré-mixage <= 6 dB (2:1 : baisser l'entrée de 2 dB retire 1 dB de compression), écrêteur <= 1,5 dB,
            # limiteur <= 2,3 dB, crête des p4 >= 12 dB (si le pré-mixage ou le limiteur y sont pour quelque chose)
            red = dg[k]['comp'] + dg[k]['clip'] + dg[k]['lim']
            over = max(2.0 * (dg[k]['comp'] - PRE_MAX_DB), 1.5 * (dg[k]['clip'] - CLIP_MAX_DB), 1.2 * (dg[k]['lim'] - 2.3),
                       (CREST_P4_MIN + 0.2 - dg[k]['crest']) * 1.5 if (spow[k] == 4 and red > 0.3) else -99)
            step = mu * eK
            if over > 0:
                step = min(step, -0.6 * over); capped.append(f_)
            elif over > -0.4 and step > 0:
                step = 0.0; capped.append(f_)
            err.append(0.0 if f_ in capped else abs(eK))
            gi[k] = float(np.clip(gi[k] * 10 ** (step / 20.0), 0.05, 12.0))
            gt[k] = float(np.clip(gt[k] * 10 ** (mu * (e3 - eK) / 20.0), 10 ** (-9 / 20), 10 ** (9 / 20)))
        # voix : médiane des répliques normales à VOICE_DB ; chaque voix >= musique + 8 dB et >= bruitages + 6 dB, mesurés dans
        # 300-3400 Hz (la bande de la parole : la musique filtrée grave de l'intro ne compte pas) ; relance : + 6 dB
        lv_n = []
        fxb = sosfiltfilt(bp_v, r['fxo'] + r['H'], axis=0)
        mub = sosfiltfilt(bp_v, r['music'], axis=0)
        for v in vinfo:
            vb = v['bus'] * (G * gv * v['adj'] * (10 ** (CRI_DB / 20) if v['cri'] else 1.0))
            l_v = rms50_db(vb, v['a'], v['b'])
            if not v['cri']: lv_n.append(l_v - 20 * math.log10(v['adj']))
            l_vb = rms50_db(sosfiltfilt(bp_v, vb[v['a']:v['b']], axis=0))
            need_fx = VOICE_OVER_FX + 0.5 - (l_vb - rms50_db(fxb, v['a'], v['b']))
            need_m = v['spec'].get('over_music_band', VOICE_OVER_MUSIC) + 0.5 - (l_vb - rms50_db(mub, v['a'], v['b']))
            need = max(0.0, need_m, need_fx)
            v['adj'] = float(min(v['adj'] * 10 ** (need / 20.0), 10 ** (6.0 / 20.0)))
        if lv_n: gv *= 10 ** ((VOICE_DB - float(np.median(lv_n))) / 20.0)
        # baisses locales du lit (musique + bruitages, jamais les voix ni les coups), une fois les coups à peu près en place
        add_c = np.zeros(n, np.float32); add_g = np.zeros(n, np.float32); n_add = 0
        if it >= 2:
            fs_all = sorted(imp_f.values())
            for k in keys:                                         # 1. émergence de chaque coup sur la seconde qui le précède
                f_ = imp_f[k]; lim = Lh[k] - EMERGE_DB[spow[k]] - 0.3
                m = (ts100 >= (f_ - 30) / FPS) & (ts100 <= (f_ - 3) / FPS)
                for g_ in fs_all:
                    if g_ < f_: m &= ~((ts100 >= (g_ - 1) / FPS) & (ts100 <= (g_ + 9) / FPS))
                for i in np.where(m & (L100 > lim + 0.05))[0]:
                    patch(add_c, ts100[i], 0.10, -(L100[i] - lim + 0.2)); n_add += 1
            La = win_max(ts100, L100, (F_NOIR - 1) / FPS, (F_NOIR + 1) / FPS)   # 2. l'accent final ressort de la ruée
            lim = La - FINAL_OVER_DB - 0.3
            m = (ts100 >= P0[25] / FPS) & (ts100 <= (F_NOIR - 3) / FPS)
            for i in np.where(m & (L100 > lim + 0.05))[0]:
                patch(add_c, ts100[i], 0.10, -(L100[i] - lim + 0.2)); n_add += 1
            tsM, LM = loud_series(ko, 0.4)                          # 3. 400 ms : rien au-dessus du coup p4 le plus fort - 1 LU
            tsV, LVM = loud_series(kweight(r['V']), 0.4)            #    (sauf si c'est une petite voix : elle n'est jamais baissée)
            p4M = max([win_max(tsM, LM, (f_ + 4) / FPS, (f_ + 6) / FPS) for f_ in p4_f] or [0.0])
            lim = p4M - GUARD_LU - 0.3
            free = np.ones_like(tsM, bool)
            for f_ in p4_f: free &= ~((tsM >= (f_ - 8) / FPS) & (tsM <= (f_ + 20) / FPS))
            free &= ~(tsM >= (F_NOIR - 4) / FPS)
            free &= (LVM[:len(tsM)] < lim - 1.0) if len(LVM) >= len(tsM) else free
            for i in np.where(free & (LM > lim + 0.05))[0]:
                patch(add_g, tsM[i], 0.2, -(LM[i] - lim + 0.2)); n_add += 1
            if n_add:
                att_c[:] = np.maximum(att_c + 0.8 * smooth(add_c, int(0.12 * SR)), ATT_MAX['coups'])
                att_g[:] = np.maximum(att_g + 0.8 * smooth(add_g, int(0.2 * SR)), ATT_MAX['garde'])
                att[:] = att_c + att_g
            # accent final : le limiteur doit en retirer moins de 1 dB
            a_, b_ = int((F_NOIR - 0.5) / FPS * SR), int((F_NOIR + 3) / FPS * SR)
            lim_acc = -20 * math.log10(max(float(r['gl'][a_:b_].min()), 1e-6))
            if lim_acc > 0.8: acc['db'] -= (lim_acc - 0.6)
            a2_, b2_ = int(F_NOIR / FPS * SR), int((F_NOIR + 8) / FPS * SR)
            l_an = rms50_db(r['AN'], a2_, b2_); l_mu = rms50_db(r['music'], a2_, b2_)
            if l_an > -100: acc['an'] = float(np.clip(acc['an'] * 10 ** ((l_mu - 2.0 - l_an) / 20.0), 0.05, 4.0))
        hist.append(dict(it=it, sonie=round(Li, 2), erreur_max=round(max(err or [0]), 2), fenetres_baissees=n_add, plafonnes=capped,
                         coups={imp_f[k]: round(Lh[k], 1) for k in keys}))
        if ok and max(err or [0]) < 0.4 and n_add == 0 and it >= 5: break
    r = assemble()
    out = r['out']
    Li = meter.integrated_loudness(out.astype(np.float64))
    kL = 10 ** ((lufs - Li) / 20.0)                               # dernier pas de sonie (minuscule) avant écriture
    for k_r in ('out', 'pre', 'H', 'music', 'fxo', 'V', 'AN'):
        r[k_r] = r[k_r] * kL
    # carton : l'accent s'éteint sans jamais remonter (RMS par image non croissante après F_NOIR + 4)
    out = r['out']
    fr0 = F_NOIR + 4; g_fr = []
    prev = None
    for f_ in range(fr0, N):
        rms_ = 10 ** (frame_rms_db(out, f_, f_ + 1, SR) / 20)
        tgt_ = rms_ if prev is None else min(rms_, prev)
        g_fr.append(tgt_ / max(rms_, 1e-9)); prev = tgt_
    gcar = np.ones(n, np.float32)
    cen = [int((f_ + 0.5) / FPS * SR) for f_ in range(fr0, N)]
    a0 = int(fr0 / FPS * SR)
    gcar[a0:] = np.interp(np.arange(a0, n), cen, g_fr).astype(np.float32)
    out = out * gcar[:, None]
    r['out'] = out
    out = np.clip(out, -ceil, ceil)
    sf.write(out_wav, out, SR, subtype='PCM_24')
    # ------------------------------------------------------------------ rapport chiffré (TL['mixage'])
    def db(v): return round(float(v), 1)
    ko = kweight(out); ts100, L100 = loud_series(ko, 0.1); tsM, LM = loud_series(ko, 0.4); tsS, LS = loud_series(ko, 3.0, hop_s=0.1)
    ts3, R3 = loud_series(kweight(sosfiltfilt(hp300, out, axis=0)), 0.1)
    dg = hit_diag(r)
    fx_all = r['fxo'] + r['H']
    sc_db = r['sc_db']
    rep = dict(cibles=dict(sonie_integree=lufs, plafond_crete_reelle_dbfs=ceil_db, coups_sonie_100ms_visee=HIT_TARGET,
                           puissance_sonore_rafale=SND_POWER, emergence_db=EMERGE_DB, crete_p4_min_db=CREST_P4_MIN,
                           pre_mixage_max_db=PRE_MAX_DB, ecreteur_max_db=CLIP_MAX_DB, pre_mixage_coups=HIT_COMP,
                           pre_mixage_autres_bruitages=FX_COMP, voix_rms50=VOICE_DB, cri_db=CRI_DB,
                           voix_sur_musique_db=VOICE_OVER_MUSIC, voix_sur_bruitages_300_3400_db=VOICE_OVER_FX,
                           musique_sous_voix_db=MUSIC_DUCK_VOICE, bruitages_sous_voix_db=FX_DUCK_VOICE, side_chain_db=SC_DEPTH,
                           side_chain=f'clé = {int(SC_KEY_S * 1000)} premières ms de chaque coup (couches transitoires) + sommet des '
                                      f'2 grands whooshs ; maintien {int(SC_HOLD_S * 1000)} ms ; relâchement {int(SC_REL_S * 1000)} ms (dB)',
                           queues_des_coups='grondements et gravats : hors pré-mixage des coups et hors side-chain, baissés sous les voix',
                           garde_fou_lu=GUARD_LU, accent_final_sur_plan25_db=FINAL_OVER_DB,
                           repliques_a_part={str(k_): v_['note'] for k_, v_ in VOICE_SPECIAL.items()}),
               iterations=hist, impacts=[], voix=[], plans=[], gain_global_db=round(20 * math.log10(G * kL), 2),
               gain_voix_db=round(20 * math.log10(gv), 2), musique_automatisation=music_keys(),
               baisses_locales_du_lit=[])
    imp_rows = []
    for k in keys:
        f_ = imp_f[k]; a_ = max(0, int((f_ - 2) / FPS * SR)); b_ = min(n, int((f_ + 10) / FPS * SR))
        f_next = min([g_ for g_ in imp_f.values() if g_ > f_] or [10 ** 9])
        i0 = int((f_ - 1) / FPS * SR); i1 = min(int((f_next - 1) / FPS * SR), int(f_ / FPS * SR + 2 * SR), n)
        t_sc = float((sc_db[i0:i1] < -3.0).sum()) / SR                # durée de la musique sous -3 dB (jusqu'au coup suivant)
        row = dict(image=f_, puissance_image=k[1], puissance_son=spow[k], sonie_100ms_visee=HIT_TARGET[spow[k]],
                   sonie_100ms=db(win_max(ts100, L100, (f_ - 0.5) / FPS, (f_ + 8) / FPS)),
                   sonie_100ms_sup_300hz=db(win_max(ts3, R3, (f_ - 0.5) / FPS, (f_ + 8) / FPS)),
                   sonie_momentanee=db(win_max(tsM, LM, (f_ + 4) / FPS, (f_ + 6) / FPS)),
                   reduction_compresseur_db=db(dg[k]['comp']), reduction_ecreteur_db=db(dg[k]['clip']),
                   reduction_limiteur_db=db(dg[k]['lim']), facteur_de_crete_db=db(dg[k]['crest']),
                   medium_sur_grave_db=db(20 * math.log10(gt[k])), gain_couches_db=db(20 * math.log10(gi[k])),
                   musique_rms50=db(rms50_db(r['music'], a_, b_)), coups_rms50=db(rms50_db(r['H'], a_, b_)),
                   musique_sous_moins_3db_apres_le_coup_s=round(t_sc, 2),
                   baisse_locale_du_lit_avant_db=db(20 * math.log10(max(float(r['attl'][int((f_ - 30) / FPS * SR):int((f_ - 1) / FPS * SR)].min()), 1e-6))))
        rep['impacts'].append(row)
        imp_rows.append(dict(image=f_, puissance_son=spow[k]))
        imp = TL['impacts'][k[0]]
        imp.pop('niveau_rms50_db', None)
        imp['niveau_mix'] = {kk_: row[kk_] for kk_ in ('sonie_100ms', 'sonie_momentanee', 'facteur_de_crete_db', 'reduction_limiteur_db')}
    chk = hit_checks(out, imp_rows, SR)
    for row, c in zip(rep['impacts'], chk['coups']):
        row.update({kk_: c[kk_] for kk_ in ('lit_max_100ms', 'emergence_db', 'marge_visee_db', 'lit_avec_coups_precedents_100ms',
                                             'emergence_avec_coups_precedents_db')})
        row['emergence_ok'] = c['ok']
    fxb = sosfiltfilt(bp_v, fx_all, axis=0); mub = sosfiltfilt(bp_v, r['music'], axis=0)
    for v in vinfo:
        vb = v['bus'] * (G * gv * v['adj'] * (10 ** (CRI_DB / 20) if v['cri'] else 1.0)) * kL
        vbb = sosfiltfilt(bp_v, vb[v['a']:v['b']], axis=0)
        l_v = rms50_db(vb, v['a'], v['b']); l_m = rms50_db(r['music'], v['a'], v['b'])
        rep['voix'].append(dict(image=v['image'], perso=v['perso'], fichier=v['ev']['name'].split('/')[-1], cri=v['cri'],
                                attaque_image=round(v['a'] / SR * FPS, 2), fin_image=round(v['b'] / SR * FPS, 2),
                                voix_rms50=db(l_v), musique_rms50=db(l_m), voix_moins_musique=db(l_v - l_m),
                                voix_300_3400=db(rms50_db(vbb)), bruitages_300_3400=db(rms50_db(fxb, v['a'], v['b'])),
                                musique_300_3400=db(rms50_db(mub, v['a'], v['b'])),
                                voix_moins_musique_300_3400=db(rms50_db(vbb) - rms50_db(mub, v['a'], v['b'])),
                                voix_moins_bruitages_300_3400=db(rms50_db(vbb) - rms50_db(fxb, v['a'], v['b'])),
                                baisse_musique_db=v['spec'].get('duck', MUSIC_DUCK_VOICE),
                                limiteur_db=db(-20 * math.log10(max(float(r['gl'][v['a']:v['b']].min()), 1e-6))),
                                gain_propre_db=db(20 * math.log10(v['adj']) + (CRI_DB if v['cri'] else 0.0))))
    for (pn, f0_, f1_, *_r) in PLANS:
        if f1_ <= f0_ or pn == 26: continue
        mM = (tsM >= f0_ / FPS) & (tsM <= f1_ / FPS)
        rep['plans'].append(dict(plan=pn, images=[f0_, f1_], sonie_court_terme_max=db(win_max(tsS, LS, f0_ / FPS, f1_ / FPS)),
                                 sonie_momentanee_max=db(win_max(tsM, LM, f0_ / FPS, f1_ / FPS)),
                                 sonie_momentanee_mediane=db(np.median(LM[mM])),
                                 sonie_100ms_max=db(win_max(ts100, L100, f0_ / FPS, f1_ / FPS))))
    S_ = {p_['plan']: p_ for p_ in rep['plans']}

    def s_inside(f0_, f1_):                                       # sonie court terme (3 s) : fenêtres ENTIÈREMENT dans [f0, f1]
        return db(win_max(tsS, LS, f0_ / FPS + 1.5, f1_ / FPS - 1.5))
    s20, s2122 = s_inside(P0[20], P0[21]), s_inside(P0[21], P0[23])
    dcal = {p_: S_[p_]['sonie_momentanee_mediane'] for p_ in PLANS_DIALOGUE_CALMES}
    dcom = {p_: S_[p_]['sonie_momentanee_mediane'] for p_ in PLANS_COMBAT}
    rep['dynamique'] = dict(combo_plan20_S_max=s20, plans_21_22_S_max=s2122, ecart_LU=db(s20 - s2122),
                            note='sonie court terme (3 s), fenêtres entièrement à l\'intérieur des plans (20 : 1086-1194 ; 21-22 : 1194-1338)',
                            dialogues_calmes_M_mediane=dcal, combat_M_mediane=dcom,
                            dialogues_calmes_mediane_des_medianes=db(np.median(list(dcal.values()))),
                            combat_mediane_des_medianes=db(np.median(list(dcom.values()))),
                            dialogues_max_100ms={p_: S_[p_]['sonie_100ms_max'] for p_ in PLANS_DIALOGUE})
    # garde-fou final + les 6 fenêtres de 400 ms les plus fortes du film
    p4M = max([rr['sonie_momentanee'] for rr in rep['impacts'] if rr['puissance_son'] == 4] or [0.0])
    free = np.ones_like(tsM, bool)
    for f_ in p4_f: free &= ~((tsM >= (f_ - 8) / FPS) & (tsM <= (f_ + 20) / FPS))
    free_nf = free & ~(tsM >= (F_NOIR - 4) / FPS)
    rep['garde_fou'] = dict(coup_p4_le_plus_fort_momentanee=p4M, limite=round(p4M - GUARD_LU, 1),
                            max_hors_coups_p4=db(LM[free_nf].max()), image_du_max=int(round(tsM[free_nf][np.argmax(LM[free_nf])] * FPS)),
                            respecte=bool(LM[free_nf].max() <= p4M - GUARD_LU + 0.05),
                            ponctuation_finale_momentanee=db(win_max(tsM, LM, F_NOIR / FPS, (F_NOIR + 12) / FPS)))
    gef = r['attl'][:n // 1600 * 1600].reshape(-1, 1600).min(1)
    zg, cur_ = [], None
    for f_, g_ in enumerate(gef):
        if g_ < 10 ** (-0.5 / 20):
            if cur_ is None: cur_ = [f_, f_, g_]
            else: cur_[1] = f_; cur_[2] = min(cur_[2], g_)
        elif cur_ is not None: zg.append(cur_); cur_ = None
    if cur_ is not None: zg.append(cur_)
    rep['baisses_locales_du_lit'] = [dict(images=[a_, b_], musique_et_bruitages_db=db(20 * math.log10(g_))) for a_, b_, g_ in zg]
    ordre = {}
    for m_ in ('sonie_100ms', 'sonie_100ms_sup_300hz', 'sonie_momentanee'):
        by = {}
        for rr in rep['impacts']: by.setdefault(rr['puissance_son'], []).append(rr[m_])
        ps = sorted(by)
        ordre[m_] = {f'p{hi_}>p{lo_}': db(min(by[hi_]) - max(by[lo_])) for lo_, hi_ in zip(ps, ps[1:])}
    rep['ordre_des_coups_ecart_min_db'] = ordre
    order = np.argsort(LM)[::-1]; top = []
    for i in order:
        f_ = int(round(tsM[i] * FPS))
        if all(abs(f_ - t_['image']) > 12 for t_ in top): top.append(dict(image=f_, sonie_momentanee=db(LM[i])))
        if len(top) >= 6: break
    rep['fenetres_400ms_les_plus_fortes'] = top
    # coup final : l'accent de la musique (image 1650) + le boum sourd, contre la ruée juste avant
    a1, b1 = int((F_NOIR - 7) / FPS * SR), int((F_NOIR - 1) / FPS * SR)
    a2, b2 = int(F_NOIR / FPS * SR), int((F_NOIR + 8) / FPS * SR)
    rep['coup_final'] = dict(chk['coup_final'], whooshs_1643_1649_rms50=db(rms50_db(r['fxo'], a1, b1)),
                             musique_1643_1649_rms50=db(rms50_db(r['music'], a1, b1)),
                             accent_musique_1650_1658_rms50=db(rms50_db(r['music'], a2, b2)), boum_1650_1658_rms50=db(rms50_db(r['AN'], a2, b2)),
                             mix_1650_1658_rms50=db(rms50_db(out, a2, b2)), correction_accent_db=db(acc['db']),
                             limiteur_1650_db=db(-20 * math.log10(max(float(r['gl'][int((F_NOIR - 0.5) / FPS * SR):int((F_NOIR + 3) / FPS * SR)].min()), 1e-6))),
                             silence_apres_1675_dbfs=db(20 * math.log10(max(float(np.abs(out[int((F_NOIR + 25) / FPS * SR):]).max()), 1e-9))))
    rep['carton'] = {k_: v_ for k_, v_ in chk['carton'].items()}
    rep['rafale'] = chk['rafale']
    rep['limiteur'] = dict(reduction_max_db=db(-20 * math.log10(max(float(r['gl'].min()), 1e-6))),
                           part_du_temps_sous_reduction_1db=round(float((r['gl'] < 10 ** (-1 / 20)).mean()) * 100, 2))
    glf = r['gl'][:n // 1600 * 1600].reshape(-1, 1600).min(1)    # par image
    zones, cur_ = [], None
    for f_, g_ in enumerate(glf):
        if g_ < 10 ** (-1 / 20):
            if cur_ is None: cur_ = [f_, f_, g_]
            else: cur_[1] = f_; cur_[2] = min(cur_[2], g_)
        elif cur_ is not None: zones.append(cur_); cur_ = None
    if cur_ is not None: zones.append(cur_)
    rep['limiteur']['zones_plus_de_1db'] = [dict(images=[a_, b_], reduction_db=db(-20 * math.log10(g_))) for a_, b_, g_ in zones]
    # relance (536) : gain effectif de la musique (piste de mix / morceau brut), par image
    def geff(f_):
        return frame_rms_db(r['music'], f_, f_ + 1, SR) - frame_rms_db(mus_raw, f_, f_ + 1, SR)
    g10 = [geff(f_) for f_ in range(528, 535)]; g11 = [geff(f_) for f_ in range(536, 553)]
    rep['relance_536'] = dict(gain_effectif_528_534_db=[db(v_) for v_ in g10], gain_effectif_536_552_db=[db(v_) for v_ in g11],
                              ecart_moyen_db=db(np.mean(g11) - np.mean(g10)), ecart_min_db=db(min(g11) - max(g10)),
                              ok=bool(np.mean(g11) - np.mean(g10) >= 6.0))
    # side-chain : la musique ne reste pas sous -3 dB plus de 0,4 s après un coup
    rep['side_chain'] = dict(musique_sous_moins_3db_s={rr['image']: rr['musique_sous_moins_3db_apres_le_coup_s'] for rr in rep['impacts']},
                             ok=bool(all(rr['musique_sous_moins_3db_apres_le_coup_s'] <= 0.4 for rr in rep['impacts'])),
                             part_du_film_sous_moins_3db_pct=round(float((sc_db < -3).mean()) * 100, 1))
    # plan 1 : les braises s'entendent (fenêtres de 10 ms sur 0-3 s où le feu est à moins de 6 dB du mix)
    fire = [e for e in others if '/feu/' in e['name']]
    if fire:
        fb = bus_of(fire, n, hp) * fx_env
        fst = G * kL * fb * (r['duck_fx1'] * r['sc_fx'] * r['attl'] * r['gf'])[:, None]
        hop = int(0.01 * SR); m3 = int(3 * SR) // hop
        fr_ = (fst[:m3 * hop].astype(np.float64) ** 2).mean(1).reshape(m3, hop).mean(1)
        mx_ = (out[:m3 * hop].astype(np.float64) ** 2).mean(1).reshape(m3, hop).mean(1)
        cnt = int((10 * np.log10(fr_ + 1e-15) >= 10 * np.log10(mx_ + 1e-15) - 6).sum())
        rep['braises_plan1'] = dict(fichier=fire[0]['name'], fenetres_10ms_a_moins_de_6db_du_mix=cnt, sur=m3, ok=bool(cnt >= 20),
                                    feu_rms_0_3s_db=db(10 * math.log10(fr_.mean() + 1e-15)), mix_rms_0_3s_db=db(10 * math.log10(mx_.mean() + 1e-15)))
    # vérifications (résumé)
    V_ = []
    def chk_(nom, ok_, val):
        V_.append(dict(verification=nom, ok=bool(ok_), valeur=val))
    for rr in rep['impacts']:
        chk_(f"coup {rr['image']} (p{rr['puissance_son']}) : émergence >= {EMERGE_DB[rr['puissance_son']]} dB sur le lit", rr['emergence_ok'], rr['emergence_db'])
        chk_(f"coup {rr['image']} : pré-mixage <= {PRE_MAX_DB} dB, écrêteur <= {CLIP_MAX_DB} dB",
             rr['reduction_compresseur_db'] <= PRE_MAX_DB + 0.2 and rr['reduction_ecreteur_db'] <= CLIP_MAX_DB + 0.1,
             [rr['reduction_compresseur_db'], rr['reduction_ecreteur_db']])
        if rr['puissance_son'] == 4:
            chk_(f"coup {rr['image']} (p4) : facteur de crête >= {CREST_P4_MIN} dB", rr['facteur_de_crete_db'] >= CREST_P4_MIN - 0.1, rr['facteur_de_crete_db'])
            chk_(f"coup {rr['image']} (p4) : limiteur <= 2,5 dB", rr['reduction_limiteur_db'] <= 2.5, rr['reduction_limiteur_db'])
    cr4 = [rr['facteur_de_crete_db'] for rr in rep['impacts'] if rr['puissance_son'] == 4]
    cr2 = [rr['facteur_de_crete_db'] for rr in rep['impacts'] if rr['puissance_image'] == 2]
    if cr4 and cr2: chk_('facteur de crête des p4 >= celui des coups p2 de l\'image (640, 651)', min(cr4) >= max(cr2) - 0.1, [min(cr4), max(cr2)])
    chk_('rafale : RMS 13 >= RMS 12b + 1 dB et >= RMS 14 + 3 dB', rep['rafale']['ok'], rep['rafale'])
    chk_('side-chain : musique sous -3 dB pendant 0,4 s au plus après chaque coup', rep['side_chain']['ok'], rep['side_chain']['musique_sous_moins_3db_s'])
    chk_('relance 536 : gain effectif de la musique 536-552 >= 528-534 + 6 dB', rep['relance_536']['ok'], rep['relance_536']['ecart_moyen_db'])
    chk_('accent final 1649-1651 >= max du plan 25 + 3 dB', rep['coup_final']['ok'], rep['coup_final']['ecart_db'])
    chk_('accent final : limiteur < 1 dB à 1650', rep['coup_final']['limiteur_1650_db'] < 1.0, rep['coup_final']['limiteur_1650_db'])
    chk_('carton : aucune remontée de plus de 1 dB du RMS par image après 1654', rep['carton']['ok'], rep['carton']['hausse_max_db'])
    if 'braises_plan1' in rep:
        chk_('plan 1 : braises audibles (>= 20 fenêtres de 10 ms à moins de 6 dB du mix sur 3 s)', rep['braises_plan1']['ok'],
             rep['braises_plan1']['fenetres_10ms_a_moins_de_6db_du_mix'])
    for vv in rep['voix']:
        om = VOICE_SPECIAL.get(vv['image'], {}).get('over_music_band', VOICE_OVER_MUSIC)
        chk_(f"voix {vv['image']} ({vv['perso']}) : >= musique + {om} dB et >= bruitages + {VOICE_OVER_FX} dB (300-3400 Hz)",
             vv['voix_moins_musique_300_3400'] >= om - 0.1 and vv['voix_moins_bruitages_300_3400'] >= VOICE_OVER_FX - 0.1,
             [vv['voix_moins_musique_300_3400'], vv['voix_moins_bruitages_300_3400']])
    p3min_ = min([rr['sonie_100ms'] for rr in rep['impacts'] if rr['puissance_son'] >= 3] or [0.0])
    dmax_ = max(rep['dynamique']['dialogues_max_100ms'].values())
    chk_('plans de dialogue : max 100 ms sous le coup p3 le plus faible', dmax_ < p3min_, [dmax_, p3min_])
    chk_('dialogues calmes moins forts que le combat (médiane des M médianes)',
         rep['dynamique']['dialogues_calmes_mediane_des_medianes'] < rep['dynamique']['combat_mediane_des_medianes'],
         [rep['dynamique']['dialogues_calmes_mediane_des_medianes'], rep['dynamique']['combat_mediane_des_medianes']])
    chk_('garde-fou 400 ms (hors coups p4 <= coup p4 le plus fort - 1 LU)', rep['garde_fou']['respecte'], rep['garde_fou']['max_hors_coups_p4'])
    rep['verifications'] = V_
    TL['mixage'] = rep
    print(f'mixage : sonie {meter.integrated_loudness(out.astype(np.float64)):.2f} LUFS, plafond {ceil_db} dBFS (crête réelle x4), '
          f'{len(hist)} itérations, gain voix {rep["gain_voix_db"]} dB')
    for h_ in hist: print('   itération', h_['it'], h_['sonie'], h_['erreur_max'], h_['fenetres_baissees'], h_['coups'])
    for rr in rep['impacts']:
        print(f"   coup {rr['image']:5d} p{rr['puissance_son']} : sonie100 {rr['sonie_100ms']:6.1f} (visée {rr['sonie_100ms_visee']:6.1f})  >300Hz {rr['sonie_100ms_sup_300hz']:6.1f}"
              f"  M {rr['sonie_momentanee']:6.1f}  lit {rr['lit_max_100ms']:6.1f} émergence {rr['emergence_db']:+5.1f} ({'ok' if rr['emergence_ok'] else 'NON'})"
              f"  comp -{rr['reduction_compresseur_db']:.1f} écrêt -{rr['reduction_ecreteur_db']:.1f} lim -{rr['reduction_limiteur_db']:.1f}"
              f"  crête {rr['facteur_de_crete_db']:.1f}  sc<-3dB {rr['musique_sous_moins_3db_apres_le_coup_s']:.2f}s  lit baissé {rr['baisse_locale_du_lit_avant_db']:.1f}")
    for rr in rep['voix']:
        print(f"   voix {rr['image']:5d} {rr['perso']:8s} {rr['fichier'][:18]:18s}: {rr['voix_rms50']:6.1f} dB, -musique {rr['voix_moins_musique']:+5.1f} "
              f"(300-3400 {rr['voix_moins_musique_300_3400']:+5.1f}), -bruitages(300-3400) {rr['voix_moins_bruitages_300_3400']:+5.1f}, limiteur {rr['limiteur_db']:.1f}")
    print('   plans (M méd / M max / 100ms max) :', ' '.join(f"{p_['plan']}:{p_['sonie_momentanee_mediane']:.0f}/{p_['sonie_momentanee_max']:.0f}/{p_['sonie_100ms_max']:.0f}" for p_ in rep['plans']))
    print('   dynamique :', {k_: rep['dynamique'][k_] for k_ in ('dialogues_calmes_mediane_des_medianes', 'combat_mediane_des_medianes', 'ecart_LU')})
    print('   garde-fou :', rep['garde_fou'])
    print('   coup final :', {k_: v_ for k_, v_ in rep['coup_final'].items()})
    print('   carton : hausse max', rep['carton']['hausse_max_db'], 'dB ; rafale :', rep['rafale'], '; relance :', rep['relance_536']['ecart_moyen_db'], 'dB')
    print('   limiteur :', rep['limiteur'])
    print('   baisses locales du lit :', rep['baisses_locales_du_lit'])
    if 'braises_plan1' in rep: print('   braises :', rep['braises_plan1'])
    bad = [v_ for v_ in V_ if not v_['ok']]
    print(f'   vérifications : {len(V_) - len(bad)}/{len(V_)} respectées' + ''.join(f"\n     NON : {v_['verification']} -> {v_['valeur']}" for v_ in bad))
    TL['musique'] = dict(fichier=os.path.relpath(MUSIC, ROOT), titre='Space Boss Battle Theme (Orbital Colossus)', auteur='Matthew Pablo',
                         licence='CC-BY 3.0', debut_dans_le_morceau_s=MO, fin_dans_le_morceau_s=round(MO + (F_NOIR + 12) / FPS, 3),
                         bpm=BPM, relance_plan11=dict(image=536, morceau_s=23.457, note='1er temps de la mesure 17'),
                         coupe_au_noir=dict(image=F_NOIR, morceau_s=60.604,
                                            note="accent le plus fort de la fenêtre 57-62 s, après un crescendo de la ruée (-4 -> -1 dB), "
                                                 "poussé de +1 dB ; la musique s'éteint en 0,3 s (avant sa note suivante, 1660) et le "
                                                 "boum sourd réel (explosion_lointaine_01) roule seul dans le carton"))
    if parts:
        r['out'] = out
        return r
    return out_wav


def measure(path):
    """ffmpeg ebur128 sur le fichier final (après AAC) -> (sonie intégrée, crête réelle dBTP, LRA)"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    txt = r.stderr
    I = TP = LRA = None
    for line in txt.splitlines()[::-1]:
        s = line.strip()
        if s.startswith('I:') and I is None: I = float(s.split()[1])
        if s.startswith('Peak:') and TP is None: TP = float(s.split()[1])
        if s.startswith('LRA:') and LRA is None: LRA = float(s.split()[1])
    return I, TP, LRA


def mux(video, wav, out):
    tmp = out + '.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)


# ------------------------------------------------------------------------------------------- timeline, crédits
def export_timeline(D, path):
    TL['sons'] = []
    from engine import audio
    for e in sorted(D.audio, key=lambda e: e['f']):
        p = audio.resolve(e['name'])
        rel = os.path.relpath(p, ROOT) if p else None
        TL['sons'].append(dict(image=round(e['f'], 2), temps_s=round(e['f'] / FPS, 3), fichier=rel, volume=e['vol'], pan=round(e['pan'], 2),
                               debut_dans_le_fichier_s=round(e.get('start', 0.0), 3), duree_s=e.get('dur'),
                               coup=e['imp'][0] if e.get('imp') else None, traitement=e.get('tag')))
    vraies = [c for c in TL['coupes'] if c.get('coupe', True) and c['image'] > 0 and c['image'] < F_NOIR]   # ni l'image 0, ni le carton
    nc = len(vraies)
    TL['film'] = dict(images=N, fps=FPS, duree_s=N / FPS, resolution='1920x1080', coupe_au_noir=F_NOIR, coupes=nc,
                      plans_a_l_image=nc + 1, coupes_par_minute=round(nc / (F_NOIR / FPS / 60.0), 1),
                      note_coupes="coupes franches de 0 à la coupe au noir, sans l'image 0 ni le carton")
    json.dump(TL, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('timeline ->', os.path.relpath(path, ROOT))


LICENCES = {'CC-BY 3.0': 'https://creativecommons.org/licenses/by/3.0/', 'CC-BY 4.0': 'https://creativecommons.org/licenses/by/4.0/'}


def write_credits(D, path):
    from engine import audio
    used = sorted({os.path.relpath(audio.resolve(e['name']), ROOT) for e in D.audio if audio.resolve(e['name'])})
    L = ["LE GRAND RAID — scène d'essai « Frappez-moi » — crédits", '',
         'MUSIQUE', "  « Space Boss Battle Theme (Orbital Colossus) » — Matthew Pablo (www.matthewpablo.com)",
         '    Licence : CC-BY 3.0 — https://creativecommons.org/licenses/by/3.0/',
         '    Page : https://opengameart.org/content/space-boss-battle-theme',
         f'    Passage utilisé : {MO:.3f} s -> {MO + (F_NOIR + 24) / FPS:.3f} s du morceau (fichier original non modifié dans le dépôt ;',
         '    dans le film : extrait découpé, passe-haut 35 Hz, filtre grave en ouverture, volume automatisé, baissé sous les petites',
         '    voix et sous les coups, accent final qui s\'éteint en 0,7 s dans le carton).', '',
         'PETITES VOIX (enregistrements des vidéos du serveur, pack de l\'utilisateur)']
    for u in used:
        if u.startswith('pack/references/son/petites_voix'): L.append('  ' + u)
    L += ['', 'BRUITAGES ET VOIX DE METALLIX (vrais enregistrements libres de droits, d\'après les catalog.json de assets/sfx)']
    for u in used:
        if not u.startswith('assets/sfx/'): continue
        key = os.path.splitext(os.path.relpath(u, paths.SFX))[0]
        e = CAT_SFX.get(key, {})
        lic = e.get('licence', '?')
        L.append(f'  {os.path.relpath(u, paths.SFX)}')
        L.append(f'    auteur : {e.get("auteur", "?")} — pack : {e.get("pack", "?")}')
        L.append(f'    licence : {lic} — source : {e.get("source", "?")}')
        if lic in LICENCES:
            mod = ('extrait découpé (silence de tête retiré), niveau modifié' if '/voix/' in u else
                   'extrait découpé, fondus et niveau modifiés, filtré (passe-haut 40 Hz), compressé avec les autres sons au mixage')
            L.append(f'    texte de la licence : {LICENCES[lic]} — modifications : {mod}')
    L += ['', 'POLICES : Montserrat (Julieta Ulanovsky et al.), Anton (Vernon Adams), SIL Open Font License 1.1 — assets/fonts/CREDITS-POLICES.txt',
          'SPRITES : planches du pack de l\'utilisateur (voir catalogue/*.json, champ « planche »).',
          'DÉCOR : « la cour de l\'école en papier », peint par le moteur (engine/decor_ecole.py).', '']
    open(path, 'w', encoding='utf-8').write('\n'.join(L))
    print('crédits ->', os.path.relpath(path, ROOT), f'({len(used)} fichiers son)')


def frames_hash(frames):
    """empreinte des listes d'affichage (une image = une fonction de sa liste d'affichage)"""
    import hashlib
    h = hashlib.sha256()
    for fr in frames: h.update(pickle.dumps(fr, protocol=4))
    return h.hexdigest()


def video_matches(D, pk_old, video):
    """la vidéo rendue montre-t-elle exactement les images de la construction actuelle ? (empreinte écrite au rendu ;
    à défaut, comparaison avec l'essai.pk qui a servi au rendu, s'il est plus ancien que la vidéo)"""
    if not os.path.exists(video): return False
    hf = video + '.images.sha256'
    cur = frames_hash(D.frames)
    if os.path.exists(hf): return open(hf).read().strip() == cur
    try:
        if os.path.getmtime(pk_old) > os.path.getmtime(video): return False
        ok = frames_hash(pickle.load(open(pk_old, 'rb'))['frames']) == cur
    except Exception:
        return False
    if ok: open(hf, 'w').write(cur + '\n')
    return ok


def verify_aac(final, wav):
    """décode le son AAC de essai.mp4, le recale sur le wav (délai de l'encodeur) et refait les mesures des coups, de l'accent
    final, du carton et de la rafale SUR CE QUE L'ON ENTEND"""
    import soundfile as sf
    from scipy.signal import correlate
    SR = 48000
    tmp = os.path.join(WORK, 'essai_aac_decode.wav')
    os.makedirs(WORK, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-map', '0:a:0', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', tmp], check=True)
    y, _ = sf.read(tmp, dtype='float32', always_2d=True)
    x, _ = sf.read(wav, dtype='float32', always_2d=True)
    seg = x[int(10 * SR):int(12 * SR)].mean(1); big = y[int(9.9 * SR):int(12.1 * SR)].mean(1)
    lag = int(np.argmax(correlate(big, seg, mode='valid', method='fft'))) - int(0.1 * SR)
    if lag > 0: y = y[lag:]
    elif lag < 0: y = np.vstack([np.zeros((-lag, 2), np.float32), y])
    n = len(x)
    y = y[:n] if len(y) >= n else np.vstack([y, np.zeros((n - len(y), 2), np.float32)])
    rows = [dict(image=i['image'], puissance_son=i.get('puissance_son', i['puissance'])) for i in TL['impacts']]
    chk = hit_checks(y, rows, SR)
    chk['decalage_aac_echantillons'] = lag
    os.remove(tmp)
    return chk


def mux_loop(D, pk, video, wav, final, lufs=-15.0, ceil=-2.0):
    """mixe, multiplexe (vidéo copiée, son AAC 256 kb/s), MESURE le fichier final et corrige jusqu'à -15,0 ±0,3 LUFS intégrés
    et une crête réelle <= -1,1 dBTP après AAC (l'AAC ajoute environ 0,7 dB de crête : plafond de départ -2,0 dBFS) ; puis
    refait les mesures des coups sur le son AAC décodé"""
    mix_audio(pk, wav, ceil_db=ceil, lufs=lufs)
    I = TP = LRA = None
    for it in range(5):
        mux(video, wav, final)
        I, TP, LRA = measure(final)
        print(f'  après AAC : {I} LUFS, crête réelle {TP} dBTP, LRA {LRA} LU (cible -15,0 ±0,3 LUFS ; crête <= -1,1 dBTP ; plafond {ceil:.2f} dBFS)')
        if I is None or TP is None: break
        ok_i = -15.3 <= I <= -14.7; ok_tp = TP <= -1.1
        if ok_i and ok_tp: break
        if not ok_i: lufs += (-15.0 - I)
        if not ok_tp: ceil -= (TP + 1.2)
        mix_audio(pk, wav, ceil_db=ceil, lufs=lufs)
    chk = verify_aac(final, wav)
    TL['mesure_son'] = dict(lufs_integre=I, crete_reelle_dbtp=TP, lra_lu=LRA, plafond_dbfs=round(ceil, 2), cible_lufs_mix=round(lufs, 2),
                            mesure='ffmpeg ebur128 (peak=true) sur essai.mp4, après encodage AAC 256 kb/s', aac=chk)
    print('  sur le son AAC décodé (décalage', chk['decalage_aac_echantillons'], 'échantillons) :')
    for c in chk['coups']:
        print(f"    coup {c['image']:5d} p{c['puissance_son']} : sonie100 {c['sonie_100ms']:6.1f}  lit {c['lit_max_100ms']:6.1f}  émergence {c['emergence_db']:+5.1f} "
              f"(visée +{c['marge_visee_db']}) {'ok' if c['ok'] else 'NON'}  [avec les coups précédents {c['emergence_avec_coups_precedents_db']:+5.1f}]  crête {c['facteur_de_crete_db']:.1f} dB")
    print('    accent final :', chk['coup_final'], '| rafale :', chk['rafale'], '| carton : hausse max', chk['carton']['hausse_max_db'], 'dB')
    return I, TP


def main():
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    pk = os.path.join(OUT, 'essai.pk')
    D = build()
    if what == 'son':
        # re-mixage + re-multiplexage SANS re-rendre l'image : seulement si les images sont identiques à celles de la vidéo
        video = os.path.join(OUT, 'essai_video.mp4')
        if not video_matches(D, pk, video):
            sys.exit("[son] les images ont changé depuis le dernier rendu (ou la vidéo manque) : lancer 'python3 -I scenes/essai.py'")
        print('[son] images identiques à celles de essai_video.mp4 : re-mixage et re-multiplexage seulement')
    D.save(pk)
    print(f'construction : {len(D.frames)} images, {len(D.audio)} évènements audio, {len(TL["impacts"])} impacts, '
          f'{len(TL["repliques"])} répliques, {len(TL["coupes"])} coupes, {len(TL["avertissements"])} avertissements')
    for w in TL['avertissements']: print('  !', w)
    if what == 'png':
        import cv2
        from engine import render
        od = os.path.join(OUT, 'controle'); os.makedirs(od, exist_ok=True)
        for f in [int(v) for v in sys.argv[2:]]:
            cv2.imwrite(os.path.join(od, f'f{f:04d}.png'), render.render_frame(D.frames[f]))
            print('  ->', os.path.join(od, f'f{f:04d}.png'))
        return
    wav = os.path.join(OUT, 'essai_mix.wav')
    video = os.path.join(OUT, 'essai_video.mp4')
    final = os.path.join(OUT, 'essai.mp4')
    if what == 'mix':
        mix_audio(pk, wav)
    if what in ('build', 'mix'):
        export_timeline(D, os.path.join(OUT, 'timeline.json'))
        write_credits(D, os.path.join(OUT, 'CREDITS-ESSAI.txt'))
        return
    if what == 'all':
        from engine import render_all
        render_all.render_film(pk, video, workers=2, chunk=120, crf=19, force=True)   # force : un morceau gardé peut dater d’un ancien réglage (étalonnage…)
        open(video + '.images.sha256', 'w').write(frames_hash(D.frames) + '\n')
    mux_loop(D, pk, video, wav, final)
    export_timeline(D, os.path.join(OUT, 'timeline.json'))
    write_credits(D, os.path.join(OUT, 'CREDITS-ESSAI.txt'))
    print('->', final)


if __name__ == '__main__':
    main()
