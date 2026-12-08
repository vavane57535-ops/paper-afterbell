"""s27 « L'anti-raid secret » — scène ENTIÈRE (#0–50). COMBAT 11 (battements #0–13, fonction `combat`) : Darky et Sasaki retiennent trois Metallix restés
dans le serveur pendant que Chann termine l'anti-raid ; les robots sont bien plus forts qu'eux (règles de puissance : des
membres contre des unités en série). Un Metallix enfonce la porte sécurisée et projette Chann contre le mur, un autre casse
le canon de Sasaki… puis un ÉCLAIR BLEU traverse le couloir : Evan détruit les trois en un instant (noyau traversé, explosion,
et le dernier éjecté HORS DU BÂTIMENT jusque dans la cour, au ralenti). Puis la SUITE #14–50 (fonction `suite`, dialogue) :
l'alarme se tait, Evan relève Chann, salle secrète et dispositif, flashback (souvenir sépia, tableau de schémas, Erzo), débat,
caisson ouvert, relais secondaire de Sasaki (voyant rouge -> orange), remise du dispositif, Evan repart en courant.
Musique composée (out/film2/s27_musique_*.wav) : « Alert! Outsider! » sous le combat -> « Security Breach » dans la salle secrète.

  python3 -I scenes2/s27_anti_raid.py [build | png [images…]]      -> out/film2/s27.mp4

Pour l'équipe dialogue : A = acteurs(D, F) (Darky, Sasaki, Chann, Evan, 3 Metallix, 3 machines de Darky).
À l'entrée, `combat` pose lui-même le décor `ecole_int` (couloir, lumière int_alarme). Musique : MUSIQUE à partir de
DEBUT_MUSIQUE s au battement #0 ; `A['cles']` reçoit les clés (image, dB) du combat (base −4 dB, −10 sous les répliques).
À la sortie (#13 fini) : décor `ecole_int` état `salle` (même lumière), caméra rendue à la scène (C.fin), plan large.
Positions (salle) : Evan debout x ≈ −90 (d 0) tourné à droite ; Chann assise contre les baies de serveurs x = 330, d = 405
(trou dans le mur derrière elle) ; Sasaki assis sonné x ≈ −330, son canon cassé par terre à côté (effet A['canon_casse']) ;
Metallix n°3 à genoux éteint x ≈ −600 ; épave en feu du n°2 x ≈ −420 ; le n°1 est resté dans la cour. Darky est à terre dans
le couloir (A['darky'].x), hors de la salle (il arrive au #40).
Lieux : couloir -> salle anti-raid (la porte enfoncée, à gauche) -> couloir (l'éclair) -> salle -> cour (C.change_lieu : le
dernier Metallix éjecté du bâtiment) -> salle. Ralentis : la frappe sur Chann (#9, moyen) et le coup final d'Evan ('fort!').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, combat2, decor2
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly
from engine.director import ease
from engine.moves import sgn
from engine import moves, ui, paths

PLAGE = range(0, 14)
MUSIQUE = 'assets/music/libres/03_tension_intrusion/alert_outsider.mp3'
DEBUT_MUSIQUE = 46.0                  # la partie dense du morceau (48 s) arrive juste après l'ouverture
LUM = 'int_alarme'
BRECHE = -720.0                       # salle : la porte sécurisée enfoncée (à gauche, hors champ)
VISE = ('r25_12', 'r25_13', 'r25_14', 'r25_15', 'r25_16', 'r25_17')     # Sasaki bras tendu : il tient son canon
BORNES = {'couloir': (-2500.0, 2500.0), 'salle': (-1650.0, 1650.0)}


# ================================================================================================ effet de la scène
@_fx.fx('r_s27_canon')
def _canon(dst, cam, age, dur, seed, p):
    """CANON DE SASAKI (même dessin que s16) ; casse 0..1 : le bout se tord, l'acier noircit, fissures.
    p : x, y (main), ang (degrés, 0 = droite), long, larg, charge 0..1, casse 0..1, alpha"""
    z = cam.z
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    x, y = float(p['x']), float(p['y']); a = math.radians(float(p.get('ang', 0.0)))
    Lc, Wc = float(p.get('long', 12.0)), float(p.get('larg', 4.4)); cs = float(p.get('casse', 0.0))
    ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux

    def P(u, v):
        return cam.w2s(x + ux * u + nx * v, y + uy * u + ny * v)
    u0 = Lc * 0.55; b = math.radians(-38.0 * cs); cb, sb = math.cos(b), math.sin(b)

    def Q(u, v):                                            # le bout, tordu autour de u0
        du = u - u0
        return P(u0 + du * cb - v * sb, du * sb + v * cb)

    def sale(c):
        return tuple(float(ci * (1.0 - 0.5 * cs) + 22.0 * cs) for ci in c)
    corps = np.array([P(-3.5, -Wc / 2), P(u0 + 0.6, -Wc / 2), P(u0 + 0.6, Wc / 2), P(-3.5, Wc / 2)], np.float32)
    bout = np.array([Q(u0, -Wc * 0.36), Q(Lc, -Wc * 0.36), Q(Lc, Wc * 0.36), Q(u0, Wc * 0.36)], np.float32)
    bague = np.array([P(Lc * 0.2, -Wc / 2), P(Lc * 0.33, -Wc / 2), P(Lc * 0.33, Wc / 2), P(Lc * 0.2, Wc / 2)], np.float32)
    fill_poly(dst, corps, sale((78, 84, 96)), al)
    fill_poly(dst, bout, sale((56, 60, 68)), al)
    fill_poly(dst, bague, sale(tuple(float(v) for v in X2._c3('or'))), al)
    line_mask_draw(dst, [np.array([P(-3.0, Wc * 0.28), P(u0, Wc * 0.24)], np.float32)], (205, 214, 228),
                   width=max(1.0, 0.25 * z), alpha=0.65 * al * (1.0 - 0.6 * cs), blur=0.0, additive=False)
    for poly in (corps, bout):
        line_mask_draw(dst, [np.vstack([poly, poly[:1]])], (18, 18, 22), width=max(1.0, 0.24 * z), alpha=0.85 * al, blur=0.0,
                       additive=False)
    if cs > 0.05:                                           # fissures et éclat arraché
        fis = [np.array([P(u0 * 0.35, Wc / 2), P(u0 * 0.6, 0.1 * Wc), P(u0 * 0.5, -0.2 * Wc), P(u0 * 0.8, -Wc / 2)], np.float32),
               np.array([P(u0 * 0.9, Wc / 2), P(u0 * 1.05, 0.0)], np.float32)]
        line_mask_draw(dst, fis, (10, 10, 12), width=max(1.0, 0.3 * z), alpha=0.95 * al * cs, blur=0.0, additive=False)
        mx, my = Q(Lc * 0.8, 0.0)
        X2._sglow(dst, mx, my, 2.2 * z, None, X2._c3('orange'), 0.5 * cs * al * (0.6 + 0.4 * math.sin(float(age) * 1.7)), p=1.5)
    ch = float(p.get('charge', 0.0))
    if ch > 0.01 and cs < 0.5:
        mx, my = Q(Lc + 0.6, 0.0)
        col = X2._c3(p.get('couleur', 'or'))
        X2._sglow(dst, mx, my, (2.5 + 4.5 * ch) * z, None, col, 0.95 * ch * al, p=1.4)
        X2._sglow(dst, mx, my, (1.0 + 1.6 * ch) * z, None, (255, 255, 255), 0.95 * ch * al, p=1.2)


# ================================================================================================ distribution et kits
def acteurs(D, F):
    S = D.kit['S']
    Dk = F.acteur('Darky', x=540.0, face=1, pose='neutre')
    T = F.acteur('Sasaki', x=640.0, face=1, pose='garde_combat')
    Ch = F.acteur('Chann', x=-300.0, face=1, pose='de_dos')
    M1 = F.acteur('Metallix', x=1500.0, face=-1)
    M2 = kit.acteur(D, 'metallix2', -400.0, 1)
    M3 = kit.acteur(D, 'metallix2', 1640.0, -1)
    E = F.acteur('Evan', x=-3000.0, face=1, pose='neutre_profil')
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    mach = []
    for k, gk in enumerate(('r12_1', 'r12_6', 'r12_2')):     # les machines de Darky (images de sa planche)
        mm = S.add('darky', x=-3000.0 - 90 * k, y=70.0, face=1, name='machine%d' % (k + 1), visible=False)
        mm.raw(gk); mach.append(mm)
    Ch.visible = M2.visible = E.visible = False
    return dict(darky=Dk, sasaki=T, chann=Ch, metallix=[M1, M2, M3], evan=E, machines=mach, cles=[(0, -4.0)])


def regles(C, A):
    E, Dk, T, Ch = A['evan'], A['darky'], A['sasaki'], A['chann']
    for M in A['metallix']:
        C.regle(M, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_ruee', 'coup_de_pied_haut', 'coup_de_poing_fort',
                              'combo_griffes'],
                coups_air=['coup_de_pied_vole', 'coup_de_pied_retourne', 'uppercut_saute'], lanceur='uppercut',
                smash='coup_de_pied_plongeant', garde='garde', touche='touche', projete='projete', a_terre=('projete', 1),
                se_releve='se_releve', course='court', saut='decolle', chute='tombe', atterrit='atterrit', derape=('atterrit', 0),
                charge='charge', rayon='tir_canon_bras', essouffle='a_genoux', vol='vol_avant', scheme='red')
    C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort',
                          'coup_de_pied_haut', 'balayette_glissee', 'rafale_de_poings'],
            coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee', 'coup_de_pied_haut'], lanceur='uppercut_pied_montant',
            smash='coup_en_pique', garde=('garde_bloque', 2), touche=('touche_leger', 1),
            projete=('touche_lourd_assis', 1), a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court',
            course='sprint', saut='saute', chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne',
            derape=('derape', 3), charge='charge_poings_serres', essouffle='pret_poings', scheme='blue', vitesse=40.0)
    C.regle(T, garde='garde_combat', touche=('touche_renverse_crie', 0), projete=('projete_et_culbute', 1), a_terre='assis_sonne_blesse',
            se_releve=False, course='court', atterrit=False, boule=False, derape='garde_combat', rayon=('main_tendue_devant_lui', 0),
            essouffle='epuise_plie_en_deux', scheme='gold')
    C.regle(Dk, garde='neutre', touche=('touche', 0), projete=('projete', 1), a_terre='a_terre', se_releve=False, course='court',
            atterrit=False, boule=False, derape='derape', essouffle='bras_ballants')
    C.regle(Ch, garde='neutre', touche='touchee', projete=('projetee', 0), a_terre='tombee_assise', course='court', se_releve=False,
            atterrit=False, boule=False, scheme='gold')


# ================================================================================================ le combat
def combat(D, S, F, A):
    """COMBAT 11 (#0–13). Générateur : `yield from combat(D, S, F, A)`."""
    E, Dk, T, Ch = A['evan'], A['darky'], A['sasaki'], A['chann']
    M1, M2, M3 = A['metallix']; MM = A['machines']
    cles = A.setdefault('cles', [(0, -4.0)]); niv = [cles[-1][1] if cles else -4.0]

    def musique(db, rampe=6):
        cles.extend([(max(0, D.f - rampe), niv[0]), (D.f + rampe, db)]); niv[0] = db

    C = combat2.Combat(D, S, M1, T, bornes=BORNES['couloir'], zmin=3.6)
    for a in (Dk, M2, M3, Ch, E): C.inscrit(a)
    regles(C, A)
    C.poussiere = 'beton'; C.matiere = 'beton'
    etat = dict(canon=1.0, charge=0.0, pos=(0.0, 0.0, 0.0))
    ou = {Dk: 'couloir', T: 'couloir', M1: 'couloir', M2: None, M3: 'couloir', Ch: 'salle', E: None}

    def sfx(nom, vol=0.7, **kw):
        return C.son(nom, vol, **kw)

    def lieu(nom):
        """coupe vers le couloir ou la salle : décor, limites, et seuls les persos qui s'y trouvent sont visibles"""
        decor2.pose(D, 'ecole_int', lumiere=LUM, etat=nom)
        C.bornes = BORNES[nom]; C.sol = 0.0
        montre(nom)

    def montre(nom):
        for a, l in ou.items(): a.visible = (l == nom)
        for mm in MM: mm.visible = False

    def veille_degats():                                  # chaque lieu (couloir, salle, cour) garde SES dégâts
        cur = D.bg.get('variant'); store = {}; dern = D.bg.get('r2dg', ())
        while True:
            v = D.bg.get('variant')
            if v != cur:
                store[cur] = dern; D.bg['r2dg'] = store.get(v, ()); cur = v
            dern = D.bg.get('r2dg', ())
            yield 1

    def ambiance():                                       # l'alarme de l'école et le bourdonnement des néons, tout du long
        while True:
            kit.sfx(D, 'tech/alarmes/alarme_evacuation_03', 0.10, dur=9.6, fi=0.4, fo=0.4)
            kit.sfx(D, 'ambiance/interieur/bourdonnement_piece_01', 0.22, dur=9.6, fi=0.4, fo=0.4)
            yield 282

    canon = D.fx('r_s27_canon', 100000, 'over', x=0.0, y=0.0, ang=0.0, alpha=0.0, long=12.0, larg=4.4, charge=0.0, casse=0.0)
    canon['keep'] = True

    def suit_canon():                                     # le canon suit la main de Sasaki quand il vise
        while True:
            if T.visible and etat['canon'] > 0 and T.gk in VISE:
                hx, hy = C._bouche(T)
                etat['pos'] = (hx - T.face * 5.0, hy - 0.5, 0.0 if T.face > 0 else 180.0)
                D.fx_set(canon, x=etat['pos'][0], y=etat['pos'][1], ang=etat['pos'][2], alpha=1.0, charge=etat['charge'])
            elif canon['p'].get('alpha', 0.0) != 0.0:
                D.fx_set(canon, alpha=0.0)
            yield 1

    def charge_canon(n=10):
        sfx('puissance/charge/montee_puissance_01', 0.45, at=T, dur=n / 30.0 + 0.2, fo=0.15)
        for i in range(n):
            etat['charge'] = (i + 1) / float(n)
            yield 1

    def bouche_canon():
        hx, hy = C._bouche(T)
        return hx - T.face * 5.0 + T.face * 12.6, hy - 0.5

    def tir(V, dist=110.0):
        """tir chargé de Sasaki à bout portant : V est repoussé (pas abattu)"""
        mx, my = bouche_canon(); etat['charge'] = 0.0; s = T.face
        sfx('tech/lasers/blaster_ressort_03', 0.9, at=T); C.effet('choc', mx, my, 0.5, 'gold', 0.0 if s > 0 else 180.0)
        e = D.fx('r_boule', 60, 'over', x=mx, y=my, r=5.0, couleur='or', sol=None)
        x, y = mx, my
        for _ in range(30):
            tx, ty = V.x - s * 6.0, V.y + V.mid
            dx, dy = tx - x, ty - y; dd = math.hypot(dx, dy)
            if dd <= 24.0: break
            x += dx / dd * 24.0; y += dy / dd * 24.0; D.fx_set(e, x=x, y=y)
            yield 1
        D.stop_fx(e, 0)
        C.effet('choc', x, y, 1.0, 'gold', 0.0 if s > 0 else 180.0); C.effet('etincelles', x, y, 0.8, 'gold', 0.0 if s > 0 else 180.0)
        sfx('explosion1', 0.8, at=x); sfx('metal2', 0.7, at=x)
        decor2.lumiere(D, x, y, '#ffd060', 0.9, 120.0, 6); decor2.choc(D, x, y, 0.5)
        kit.impact(D, T, V, 3, 'tir de canon')
        C._libere(V); C._pose_touche(V, T); S.act(V, C._r_recul(V, s, dist, 16, poussiere=True))
        C.rig.coup(s, 0.0, 0.6)

    def court(a, x1, dur, fin='guard', retard=0):
        """le perso arrive en courant jusqu'à x1 (tâche)"""
        def g():
            if retard: yield int(retard)
            a.visible = True; a.y = 0.0; a.face = sgn(x1 - a.x) or a.face
            C._joue(a, 'run', fps=24, loop='loop', air=False)
            yield from D.move(a, x=x1, dur=dur, e='out')
            if fin: C._pose(a, fin, air=False)
        return S.act(a, g())

    def marche(a, x1, dur, d1=None, fin=None):
        """le robot avance d'un pas lourd (tâche)"""
        def g():
            a.face = sgn(x1 - a.x) or a.face; a.play('marche', fps=10, loop='loop')
            x0, d0 = a.x, a.d
            for i in range(1, int(dur) + 1):
                u = i / float(dur)
                a.x = x0 + (x1 - x0) * u
                if d1 is not None: a.d = d0 + (d1 - d0) * u
                if i % 12 == 6: kit.sfx(D, 'tech/pas_robot/pas_metal_beton_01', 0.35, at=a)
                yield 1
            if fin: a.pose(fin)
            else: C._pose(a, 'guard', air=False)
        return S.act(a, g())

    def explose_machine(mm):
        x, y = mm.x, mm.y + 14.0
        mm.visible = False
        C.explosion(x, y, 0.7, 'fire')
        D.fx('r_debris', 50, 'over', x=x, y=y, n=14, force=5.0, matiere='metal', taille=2.0)
        sfx('metal4', 0.8, at=x)
        kit.impact(D, M3, 'machine', 3, 'machine de Darky détruite')

    def vole_machine(mm, tx, ty, n, retard):
        yield int(retard)
        mm.visible = True
        x0, y0 = mm.x, mm.y
        for i in range(1, int(n) + 1):
            u = i / float(n); ue = ease(u, 'in')
            mm.x = x0 + (tx - x0) * ue; mm.y = y0 + (ty - y0) * u + 24.0 * math.sin(math.pi * u)
            if i % 4 == 1: C.effet('poussiere', mm.x - 14.0, mm.y + 4.0, 0.2, sens=-1)
            yield 1

    def machines_detruites():
        """#3 : Darky lance trois machines sur le Metallix de droite ; il les détruit l'une après l'autre, aussitôt"""
        ATT = (('coup_de_poing', 3, 14.0), ('griffe_montante', 0, 12.0), ('coup_de_pied', 2, 14.0))
        cibles = []
        for anim, ci, fps in ATT:
            if anim == 'griffe_montante': fx_, fy_ = M3.x + M3.face * 18.0, M3.y + 26.0
            else:
                M3.pose(anim, ci); fx_, fy_ = C._bouche(M3)
            cibles.append((fx_ + M3.face * 24.0, fy_ - 14.0))
        C._pose(M3, 'guard', air=False)
        arr = [30, 39, 48]; pre = [int(round(ci * 30 / fps)) for _, ci, fps in ATT]
        for k, mm in enumerate(MM):
            mm.warp(Dk.x - 330.0 - 50 * k, 70.0 + 20 * k); mm.face = 1
            D.go(vole_machine(mm, cibles[k][0], cibles[k][1], arr[k] - 6 * k, 6 * k), 'act')
        sfx('tech/propulseurs/reacteur_vaisseau_grave_01', 0.6, at=Dk, dur=1.8, fo=0.4)
        for t in range(arr[-1] + 2):
            for k, (anim, ci, fps) in enumerate(ATT):
                if t == arr[k] - pre[k]:
                    C._libere(M3); M3.face = -1; M3.play(anim, fps=fps, loop='once'); sfx('whoosh2', 0.5, at=M3)
                if t == arr[k]: explose_machine(MM[k])
                if 4 <= arr[k] - t <= 10: C.rig.interet(MM[k].x, MM[k].y, 0.5)
            yield 1
        yield 6
        C._pose(M3, 'guard', air=False)

    def vol_mur_chann():
        """#9 : Chann projetée contre le mur des baies de serveurs (au fond), elle glisse jusqu'au sol"""
        Ch.face = 1; Ch.play('projetee', fps=10, loop='once', air=True)
        x0, y0 = Ch.x, Ch.y; xw, yw, dw = 330.0, 46.0, 405.0
        n = 22
        for i in range(1, n + 1):
            u = i / float(n)
            Ch.x = x0 + (xw - x0) * u; Ch.y = y0 + (yw - y0) * u + 34.0 * u * (1 - u); Ch.d = dw * u ** 1.3
            yield 1
        decor2.degat(D, xw, 'mur', 30.0, y=yw); decor2.choc(D, xw, yw, 0.9, profondeur=dw)
        C.effet('choc', xw, yw, 1.0, 'white', 0.0, d=dw - 5.0); C.effet('debris', xw, yw, 1.0, d=dw - 8.0)
        C.effet('etincelles', xw, yw, 0.8, 'gold', 90.0, spread=300, d=dw - 6.0)
        sfx('mur', 1.0, at=xw, coup=4); sfx('puissance/electricite/court_circuit_02', 0.7, at=xw)
        C.rig.coup(1.0, 0.0, 0.8)
        Ch.face = -1; Ch.pose('touchee', air=True)
        yield 6
        for i in range(1, 9):
            Ch.y = yw * (1.0 - ease(i / 8.0, 'in'))
            yield 1
        Ch.y = 0.0; Ch.air = False; Ch.pose('tombee_assise')
        C.effet('poussiere', xw, 0.0, 0.6, sens=0, d=dw - 4.0); sfx('chute', 0.6, at=xw)

    def canon_tombe(x, y, ang):
        """le canon cassé tombe des mains de Sasaki et reste par terre, fumant"""
        dc = D.fx('r_s27_canon', 100000, 'over', x=x, y=y, ang=ang, alpha=1.0, long=12.0, larg=4.4, casse=0.0); dc['keep'] = True
        A['canon_casse'] = dc
        C.effet('choc', x, y, 0.7, 'gold', 0.0); C.effet('etincelles', x, y, 0.9, 'gold', 90.0, spread=360)
        D.fx('r_eclair', 40, 'over', x=x + 6.0, y=y, r=8.0, n=3, couleur='cyan')
        sfx('puissance/electricite/court_circuit_01', 0.9, at=x); sfx('metal2', 0.8, at=x)
        vx, vy = 2.4, 3.2
        for i in range(1, 40):
            x += vx; y += vy; vy -= 0.45; ang += 17.0; vx *= 0.97
            if y <= 1.5:
                y = 1.5
                if abs(vy) < 1.6: break
                vy = -vy * 0.35; vx *= 0.6; sfx('metal1', 0.5, at=x)
            D.fx_set(dc, x=x, y=y, ang=ang, casse=min(1.0, i / 6.0))
            yield 1
        D.fx_set(dc, y=1.5, ang=-12.0, casse=1.0)
        D.fx('r_poussiere', 140, 'over', x=x + 4.0, y=3.0, n=8, taille=4.0, couleur='fumee', dir=90, ouverture=30, vitesse=0.5,
             montee=0.4, alpha=0.5)['keep'] = True
        D.fx('r_eclair', 30, 'over', x=x + 4.0, y=2.5, r=6.0, n=2, couleur='cyan', delay=20)

    def noyau_detruit(M):
        """#13 (1) : traversé de part en part, le noyau grille, il s'effondre"""
        cx, cy = M.x, M.y + M.mid
        C.effet('etincelles', cx, cy, 1.0, 'blue', 0.0, spread=220)
        D.fx('r_eclair', 34, 'over', attach=M, off=(0.0, M.mid), r=16.0, n=4, couleur='blanc')
        sfx('puissance/electricite/court_circuit_03', 0.9, at=M)
        yield 3
        M.play('court_circuit', fps=10, loop='once')
        yield 12
        M.pose('a_genoux_eteint'); sfx('chute', 0.6, at=M); C.effet('poussiere', M.x, 0.0, 0.5, sens=0)
        D.fx('r_poussiere', 200, 'over', x=M.x, y=M.y + 24.0, n=8, taille=4.0, couleur='fumee', dir=90, ouverture=30, vitesse=0.4,
             montee=0.4, alpha=0.45)['keep'] = True

    def explose(M, n):
        """#13 (2) : une fraction de seconde après le choc, le deuxième explose"""
        yield int(n)
        x, y = M.x, M.y + M.mid
        etat['epave'] = x
        M.visible = False; ou[M] = None; S.halt(M)
        C.explosion(x, y, 1.3, 'fire')
        D.fx('r_debris', 60, 'over', x=x, y=y, n=22, force=6.5, matiere='metal', taille=2.6)
        sfx('metal4', 0.9, at=x); D.flash(3, alpha=0.35)

    def recentre_d(a, n=5):
        d0 = a.d
        for i in range(1, n + 1):
            a.d = d0 * (1.0 - i / float(n))
            yield 1

    D.go(veille_degats(), 'real'); D.go(ambiance(), 'real'); D.go(suit_canon(), 'act')

    # ============================================================ #0 : les Metallix attaquent le couloir
    lieu('couloir')
    Dk.warp(540.0, 0.0); Dk.face = 1; Dk.pose('neutre'); T.warp(640.0, 0.0); T.face = 1; C._pose(T, 'guard')
    M1.warp(1500.0, 0.0); M3.warp(1640.0, 0.0); M1.face = M3.face = -1
    C.camera(True, coupe=True); C.sujets(M1, M3, meneur=M1)
    court(M1, 905.0, 36); court(M3, 1015.0, 42)
    for k in range(4): kit.sfx(D, 'tech/pas_robot/pas_metal_beton_01', 0.5, at=M1, f=D.f + 2 + 9 * k)
    yield 24
    C.sujets(T, M1, meneur=M1)
    yield 14
    # ============================================================ #1 : Sasaki tire, les robots encaissent à peine
    Dk.pose('poing_leve_bras_plie')
    yield from C.boules(T, M1, n=4, esquives=(0, 2), pw=2, intervalle=5, scheme='gold', vitesse=17.0)
    C.sujets(M1, T, meneur=M1)
    yield from C.ruee(M1, T, 'coup_de_poing_ruee', pw=2, res='block', pousse=24.0)
    yield from C.combo(M1, T, coups=['coup_de_pied', 'coup_de_poing', 'combo_griffes'], pw=1, pw_fin=2, fin='recul', blocs=(0,))
    yield from C.recule(M1, 60.0, 9)                                  # il joue avec eux
    # ============================================================ #2–3 : « À GAUCHE ! » — le tir à bout portant, les machines
    ou[M2] = 'couloir'; M2.warp(T.x - 430.0, 0.0); M2.visible = True
    court(M2, T.x - 60.0, 15)
    Dk.face = -1
    C.sujets(Dk, T, M2, meneur=M2)
    F.bg(2, pose='pointe_du_doigt', pos='cri')
    yield 15
    C._libere(T); T.look(M2); C._pose(T, 'rayon')
    yield from charge_canon(8)
    yield from tir(M2, 120.0)
    yield 10
    C._pose(T, 'guard')
    Dk.face = 1; Dk.pose('bras_tendu_poing')
    C.sujets(Dk, M1, meneur=Dk)
    yield 8
    C.sujets(M1, M3, meneur=M3)
    yield from machines_detruites()
    # ============================================================ #4–5 : dos à dos, les trois robots resserrent l'étau
    C.camera(False)
    for a in (M1, M2, M3): C._libere(a)
    xc = (T.x + Dk.x) / 2.0
    T.warp(xc - 24.0, 0.0); T.face = -1; C._pose(T, 'guard'); Dk.warp(xc + 26.0, 0.0); Dk.face = 1; Dk.pose('neutre')
    M2.warp(xc - 160.0, 0.0); M1.warp(xc + 160.0, 0.0); M3.warp(xc + 250.0, 0.0)
    n45 = F.duree(4) + F.duree(5) + 26
    marche(M2, xc - 96.0, n45); marche(M1, xc + 104.0, n45); marche(M3, xc + 190.0, n45)
    kit.plan_groupe(D, M2, T, Dk, M1, duree=24, hc=95.0)
    musique(-10.0)
    yield 24
    yield from F.L(4, cadre='gros', pose='pointe_choc')
    yield from F.L(5, cadre='gros', pose='bras_ouverts_exaspere')
    musique(-4.0)
    # ============================================================ ils sont balayés : Sasaki au tapis, Darky projeté au bout du couloir
    C.camera(True, coupe=True)
    for a in (M1, M2, M3): S.halt(a); C._pose(a, 'guard', air=False)
    C.sujets(M2, T, meneur=M2)
    yield from C.frappe(M2, T, 'coup_de_pied', pw=3, reaction=dict(kind='sol', glisse=30.0, releve=False))
    C.sujets(M1, Dk, meneur=M1)
    yield from C.ruee(M1, Dk, 'coup_de_poing_ruee', pw=4,
                      reaction=dict(kind='envol', vx=24.0, vy=6.5, g=0.3, fin='sol', releve=False))
    yield from C.attendre(Dk, maxi=90)
    yield 12
    # ============================================================ #6–8 : la salle secrète, Chann et l'installation
    C.camera(False)
    lieu('salle')
    Ch.warp(-300.0, 0.0); Ch.d = 0.0; Ch.face = 1; Ch.pose('de_dos')
    kit.plan_large(D, -230.0, z=3.4, duree=120, pousse=1.05)
    kit.sfx(D, 'tech/clavier/clavier_rapide_01', 0.5, dur=3.4, fo=0.4)
    kit.sfx(D, 'tech/machines/serveur_nas_en_marche_01', 0.35, dur=5.0, fi=0.3, fo=0.6)
    yield 14
    F.info('', 'PROJET ANTI-RAID.', style='info', pos='haut', dur=150); e7 = D.uis[-1]
    yield 30
    F.carte(8, style='alerte', pos='haut', slot=1, dur=110); e8 = D.uis[-1]
    yield 22
    sfx('metal3', 0.35, at=BRECHE); decor2.choc(D, BRECHE, 40.0, 0.35, rayon=900.0)          # on cogne contre la porte
    yield 22
    sfx('metal3', 0.45, at=BRECHE); decor2.choc(D, BRECHE, 40.0, 0.45, rayon=900.0)
    Ch.face = -1; Ch.pose('peur_mains_visage')
    yield 12
    # ============================================================ #9 : un Metallix traverse la porte — Chann projetée contre le mur
    ou[M1] = 'salle'; M1.visible = True; M1.d = 0.0; M1.warp(BRECHE - 60.0, 0.0); M1.face = 1
    D.fx('r_debris', 60, 'over', x=BRECHE + 50.0, y=30.0, n=22, force=7.0, dir=10.0, ouverture=60.0, matiere='metal', taille=2.6)
    C.effet('poussiere', BRECHE + 40.0, 0.0, 1.4, sens=1); C.effet('onde', BRECHE + 30.0, 30.0, 1.0, 'white')
    sfx('metal4', 1.0, at=BRECHE); sfx('puissance/metal/metal_fracas_03', 0.8, at=BRECHE)
    decor2.choc(D, BRECHE, 30.0, 0.9, rayon=900.0); D.flash(2, alpha=0.3)
    C.camera(True); C.sujets(M1, Ch, meneur=M1)
    yield from C.frappe(M1, Ch, 'coup_de_poing_ruee', pw=4, ralenti='moyen', reaction='aucune', glisse=9999.0, recup=4)
    tv = S.act(Ch, vol_mur_chann()); C.sujets(Ch, M1, meneur=Ch)
    yield 14
    D.glitch(3, 0.8); sfx('tech/machines/disjoncteur_coupure_01', 0.8); sfx('tech/glitch/interference_hf_01', 0.5, dur=0.8)
    decor2.lumiere(D, 0.0, 86.0, '#ff3020', 1.0, 260.0, 14)                     # l'installation s'interrompt
    for e in (e7, e8): e['dur'] = max(1, min(e['dur'], D.f - e['t0']))         # ses cartons s'éteignent avec le glitch
    yield from D.join(tv)
    # ============================================================ #10–11 : « NON ! » ; le robot avance vers le noyau, le canon de Sasaki
    marche(M1, -70.0, 120, d1=60.0, fin='tend_la_main')
    C.camera(False)
    musique(-10.0)
    d_ch = Ch.d; Ch.d = 0.0                       # triche de gros plan : au pied du mur du fond, elle serait floue et minuscule
    kit.gros_plan(D, Ch, taille=0.8, tete=0.28)
    yield from F.L(10, pos='cri')
    Ch.d = d_ch
    musique(-4.0)
    C.camera(True, coupe=True)
    ou[T] = 'salle'; T.visible = True; T.warp(BRECHE - 40.0, 42.0); T.face = 1; T.d = 0.0; T.rot = 0.0
    C.sujets(T, M1, meneur=T)
    T.play('vol_en_avant', fps=16, loop='loop', air=True); sfx('whoosh2', 0.6, at=T)
    yield from D.move(T, x=-380.0, y=0.0, dur=16, e='out')
    T.air = False; C._pose(T, 'guard', air=False); C.effet('poussiere', T.x, 0.0, 0.3, sens=0)
    yield 4
    T.look(M1); C._pose(T, 'rayon')
    D.go(charge_canon(16), 'act')
    ou[M2] = 'salle'; M2.visible = True; M2.d = 0.0; M2.warp(BRECHE - 70.0, 0.0); M2.face = 1; S.halt(M2)
    C.sujets(T, M2, meneur=M2)
    yield 6
    ang0 = etat['pos'][2]
    yield from C.frappe(M2, T, 'coup_de_pied_haut', pw=3, reaction=dict(kind='sol', glisse=36.0, releve=False), glisse=9999.0,
                        recup=1)
    etat['canon'] = 0.0; etat['charge'] = 0.0
    D.go(canon_tombe(etat['pos'][0], etat['pos'][1], ang0), 'act')
    ou[M3] = 'salle'; M3.visible = True; M3.d = 0.0; M3.warp(BRECHE - 60.0, 0.0); S.halt(M3)
    court(M3, -600.0, 14)
    C.sujets(M2, T, M1, meneur=M1)
    yield 34
    # ============================================================ #12 : un éclair bleu traverse le couloir
    C.camera(False)
    lieu('couloir')
    xd = Dk.x
    kit.plan_large(D, xd + 70.0, z=4.0, duree=48, pousse=1.02)
    yield 8
    E.visible = True; E.d = 0.0; E.warp(xd - 420.0, 0.0); E.face = 1; E.play('sprint', fps=30, loop='loop')
    E.trail_n = 5; E.trail_alpha = 0.5; E.trail_step = 1
    sfx('puissance/grondements/passage_rapide_01', 0.9, at=Dk); sfx('dash', 0.8, at=Dk)
    D.fx('r_vent', 16, 'over', dir=0.0, n=22, alpha=0.4)
    for i in range(9):
        xa = E.x; E.x += 115.0
        D.fx('r_trainee', 10, 'over', x=xa, y=E.y + 15.0, x2=E.x, y2=E.y + 15.0, l=7.0, couleur='bleu', alpha=0.85, fadeout=4.0)
        if i % 2 == 0: C.effet('poussiere', E.x, 0.0, 0.5, sens=-1)
        if i == 3:
            decor2.choc(D, E.x, 20.0, 0.7, rayon=900.0)
            D.fx('r_eclair', 8, 'over', x=E.x, y=18.0, r=18.0, n=3, couleur='bleu')
        yield 1
    E.visible = False; E.trail_n = 0
    Dk.face = 1; Dk.pose('assis_bras_ecartes')
    yield 20
    # ============================================================ #13 : les trois Metallix détruits en un instant
    ou[E] = 'salle'
    lieu('salle')
    E.warp(BRECHE - 120.0, 0.0); E.face = 1; E.d = 0.0; E.visible = True
    for a in (M1, M2, M3): S.halt(a)
    M3.face = 1; C._pose(M3, 'guard', air=False); M2.look(T); C._pose(M2, 'guard', air=False)
    C.camera(True, coupe=True); C.sujets(E, M3, meneur=E)
    musique(-2.0)
    yield from C.frappe(E, M3, 'crochet_trainee', pw=4, vite=1.6, recup=1, glisse=9999.0, reaction='aucune')
    S.act(M3, noyau_detruit(M3))
    C.sujets(E, M2, meneur=E)
    yield from C.homing(E, M2, n=1, pw=3, fin='aucune')
    D.go(explose(M2, 5), 'act')
    yield from C.retombe(E, garde=False)
    S.halt(M1); M1.face = -1; C._pose(M1, 'guard', air=False); S.act(M1, recentre_d(M1, 5))   # il tente de se retourner
    C.sujets(E, M1, meneur=E)
    musique(-16.0, rampe=4)
    yield from C.change_lieu(E, M1, 'cour', lumiere='crepuscule', etat='ruine', coup='coup_de_poing_fort', pw=5, ralenti='fort!',
                             x=1500.0, vx=36.0, fin='sol')
    ou[M1] = 'cour'; montre('cour')                                      # éjecté du bâtiment : il traverse la cour
    musique(-3.0, rampe=3)
    k, px = 0, M1.x
    while k < 120:
        k += 1
        yield 1
        if k > 14 and M1.y <= 0.5 and abs(M1.x - px) < 0.3: break
        px = M1.x
    S.halt(M1); M1.y = 0.0; M1.rot = 0.0; M1.pose('projete', 1)
    D.fx('r_eclair', 40, 'over', attach=M1, off=(0.0, 8.0), r=16.0, n=4, couleur='blanc')
    D.fx('r_poussiere', 90, 'over', x=M1.x, y=6.0, n=10, taille=6.0, couleur='fumee', dir=90, ouverture=40, vitesse=0.5, montee=0.4,
         alpha=0.5)
    sfx('puissance/electricite/court_circuit_04', 0.9, at=M1)
    yield 22
    # retour dans la salle : Evan au milieu des épaves
    C.camera(False)
    lieu('salle')
    E.warp(-250.0, 0.0); E.face = -1; E.y = 0.0; E.d = 0.0; E.trail_n = 0; E.pose('pret_poings')
    xe = etat.get('epave', -420.0)
    D.fx('r_feu', 100000, 'over', mode='foyer', x=xe, y=0.0, l=9.0, h=16.0, fumee=True)['keep'] = True
    kit.plan_large(D, -400.0, z=3.6, hc=95.0, duree=60, pousse=1.04)
    sfx('puissance/debris/retombee_debris_02', 0.5)
    yield 50
    C.fin()


# ================================================================================================ SUITE #14–50 (dialogue)
# Après le combat : l'alarme se tait, la lumière revient (int_neon) ; Evan apparaît devant Chann, l'aide à se relever ; ils
# passent dans la SALLE SECRÈTE (même décor, x = XS, lumière cyan) : le caisson et son dispositif (accessoires dessinés
# r_s27_caisson / r_s27_dispositif, au premier plan, d = DC) ; FLASHBACK #21–27 (même salle, lumière du soir + traitement
# souvenir sépia clair r_s27_souvenir, tableau de schémas r_s27_tableau, Erzo) ; débat ; Chann ouvre le caisson, Sasaki branche
# son énergie sur le relais secondaire (voyant rouge -> orange), « Activation d'urgence disponible. », remise du dispositif ;
# Evan repart en courant (sort à droite).
XS = 1300.0                          # salle secrète : centre du caisson
DC = 18.0                            # profondeur du caisson et du relais (juste derrière les persos)
YD = 35.0                            # hauteur du dispositif qui flotte dans le caisson
RU = -52.0                           # relais secondaire : x relatif au caisson
MUS_B = 'assets/music/libres/03_tension_intrusion/security_breach.mp3'
CREDIT = ("« Alert! Outsider! » par Alexandr Zhelanov (https://soundcloud.com/alexandr-zhelanov) — CC-BY 3.0, OpenGameArt ; "
          "« Security Breach » by Eric Matyas www.soundimage.org (Soundimage, attribution DANS la vidéo)")
SEPIA = np.array([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]], np.float32)     # BGR -> BGR


def _hx(c): return ui.hexc(c)


def _mixc(a, b, u):
    return tuple(float(x + (y - x) * u) for x, y in zip(_hx(a), _hx(b)))


@_fx.fx('r_s27_caisson')
def _caisson(dst, cam, age, dur, seed, p):
    """CAISSON DU DISPOSITIF (au centre de la salle secrète) + RELAIS SECONDAIRE à sa gauche + écran holographique de Chann.
    p : x, d, alpha, ouvert 0..1 (la vitre avant remonte), voyant 0..1 (rouge -> orange), relais 0..1 (énergie de Sasaki),
    ecran 0..1 (panneau de réglages)."""
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    age = float(age); z = cam.z; x0 = float(p['x'])
    ouv, vo, rel, ec = (float(p.get(k, 0.0)) for k in ('ouvert', 'voyant', 'relais', 'ecran'))

    def P(u, v): return cam.w2s(x0 + u, v)

    def R(u0, v0, u1, v1): return np.array([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], np.float32)

    def E(cu, cv, ru, rv, n=16): return np.array([P(cu + ru * math.cos(t), cv + rv * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], np.float32)
    noir = (14.0, 12.0, 10.0); lw = max(1.0, 0.16 * z)
    fill_poly(dst, E(0, 0, 24, 2.4, 22), (0, 0, 0), 0.38 * al, blur=2.0)                   # ombres au sol
    fill_poly(dst, E(RU, 0, 10, 1.6, 16), (0, 0, 0), 0.32 * al, blur=2.0)
    # ---- relais secondaire + câble vers le socle
    cab = np.array([P(RU + 7, 1.2), P(RU + 16, 0.6), P(-12, 0.6), P(-17, 1.4)], np.float32)
    line_mask_draw(dst, [cab], (20, 22, 26), width=max(1.5, 0.9 * z), alpha=0.95 * al, blur=0.0, additive=False)
    fill_poly(dst, R(RU - 7, 0, RU + 7, 18), _hx('#3a414c'), al)
    fill_poly(dst, R(RU - 7, 16.8, RU + 7, 18), (255, 255, 255), 0.16 * al)
    fill_poly(dst, R(RU + 3.5, 0, RU + 7, 18), (0, 0, 0), 0.25 * al)
    fill_poly(dst, R(RU - 4.5, 7, RU + 2.5, 11.5), _hx('#16181c'), al)                     # la prise
    for k in range(3):
        cx, cy = P(RU - 3.5 + 3.0 * k, 14.2)
        col = X2._c3('or') if rel > 0.05 else X2._c3('cyan')
        fill_poly(dst, E(RU - 3.5 + 3.0 * k, 14.2, 0.8, 0.8, 8), tuple(float(c) for c in col), al * (0.45 + 0.55 * rel))
        X2._sglow(dst, cx, cy, 1.6 * z, None, col, (0.25 + 0.6 * rel) * al, p=1.5)
    if rel > 0.02:                                                                          # l'énergie file dans le câble
        px, py = P(RU - 1, 9.2)
        X2._sglow(dst, px, py, 5.0 * z, None, X2._c3('or'), 0.7 * rel * al, p=1.5)
        for k in range(5):
            u = (age * 0.045 + k / 5.0) % 1.0
            ux = RU + 7 + (-17 - RU - 7) * u
            qx, qy = P(ux, 1.0)
            X2._sglow(dst, qx, qy, 1.8 * z, None, X2._c3('or'), 0.9 * rel * al, p=1.4)
    # ---- socle
    fill_poly(dst, R(-18, 0, 18, 4), _hx('#20242a'), al)
    fill_poly(dst, R(-14, 4, 14, 20), _hx('#3b424d'), al)
    fill_poly(dst, R(9, 4, 14, 20), (0, 0, 0), 0.28 * al)
    fill_poly(dst, R(-14, 18.6, 14, 20), (255, 255, 255), 0.16 * al)
    fill_poly(dst, R(-9, 7, 9, 16.5), _hx('#262b33'), al)                                    # panneau avant
    for q in (R(-14, 4, 14, 20), R(-18, 0, 18, 4)):
        line_mask_draw(dst, [np.vstack([q, q[:1]])], noir, width=lw, alpha=0.7 * al, blur=0.0, additive=False)
    rouge, orange = '#ff2a1a', '#ff9a1a'
    col = _mixc(rouge, orange, vo)
    clig = (0.35 + 0.65 * (math.sin(age * 0.24) > -0.2)) if vo < 0.5 else 1.0
    vx, vy = P(0, 12.0)
    fill_poly(dst, E(0, 12.0, 2.0, 2.0, 14), (30.0, 30.0, 34.0), al)
    fill_poly(dst, E(0, 12.0, 1.4, 1.4, 14), col, al * (0.5 + 0.5 * clig))
    X2._sglow(dst, vx, vy, 6.0 * z, None, col, 0.75 * clig * al, p=1.5)
    X2._sglow(dst, vx, vy, 1.6 * z, None, (255, 255, 255), 0.5 * clig * al, p=1.3)
    # ---- caisson de verre (fond teinté, montants), lueur du noyau
    fill_poly(dst, R(-12, 20, 12, 50), _hx('#9fdcec'), 0.10 * al)
    gx, gy = P(0, YD)
    X2._sglow(dst, gx, gy, 16.0 * z, 13.0 * z, X2._c3('cyan'), 0.30 * al * (0.85 + 0.15 * math.sin(age * 0.13)), p=1.6)
    for u in (-12.5, 12.5):
        fill_poly(dst, R(u - 1.0, 20, u + 1.0, 50), _hx('#4a525e'), al)
        line_mask_draw(dst, [np.array([P(u - 1.0, 20), P(u - 1.0, 50)], np.float32)], (255, 255, 255), width=max(1.0, 0.12 * z),
                       alpha=0.25 * al, blur=0.0, additive=False)
    if ouv < 0.99:                                                                          # vitre avant (remonte à l'ouverture)
        dy = 30.0 * ouv; a = 1.0 - ouv
        fill_poly(dst, R(-11.5, 20 + dy, 11.5, 50), _hx('#cfefff'), 0.10 * al * a)
        line_mask_draw(dst, [np.array([P(-9.5, 23 + dy), P(-3.0, min(49.0, 46 + dy))], np.float32),
                             np.array([P(-6.5, 23 + dy), P(-2.0, min(49.0, 33 + dy))], np.float32)],
                       (255, 255, 255), width=max(1.0, 0.35 * z), alpha=0.32 * al * a, blur=0.5, additive=True)
        line_mask_draw(dst, [np.array([P(-11.5, 20 + dy), P(11.5, 20 + dy)], np.float32)], (255, 255, 255), width=max(1.0, 0.2 * z),
                       alpha=0.4 * al * a, blur=0.0, additive=True)
    # ---- chapeau
    fill_poly(dst, R(-14.5, 50, 14.5, 55), _hx('#3b424d'), al)
    fill_poly(dst, R(-14.5, 54.2, 14.5, 55), (255, 255, 255), 0.18 * al)
    fill_poly(dst, R(9.5, 50, 14.5, 55), (0, 0, 0), 0.25 * al)
    line_mask_draw(dst, [np.vstack([R(-14.5, 50, 14.5, 55), R(-14.5, 50, 14.5, 55)[:1]])], noir, width=lw, alpha=0.7 * al, blur=0.0,
                   additive=False)
    for u in (-8.0, 0.0, 8.0):
        lx, ly = P(u, 52.5)
        X2._sglow(dst, lx, ly, 1.5 * z, None, X2._c3('cyan'), 0.7 * al, p=1.4)
    # ---- écran holographique des réglages (au-dessus du relais)
    if ec > 0.02:
        a = ec * al * (0.9 + 0.1 * math.sin(age * 0.9))
        x0s, y0s = P(-50, 52); x1s, y1s = P(-24, 37)
        rect = np.array([(x0s, y0s), (x1s, y0s), (x1s, y1s), (x0s, y1s)], np.float32)
        c = X2._c3('cyan')
        X2._sglow(dst, (x0s + x1s) / 2, (y0s + y1s) / 2, (x1s - x0s) * 0.7, (y1s - y0s) * 0.9, c, 0.22 * a, p=1.4)
        fill_poly(dst, rect, tuple(float(v) for v in c), 0.16 * a, additive=True)
        line_mask_draw(dst, [np.vstack([rect, rect[:1]])], tuple(float(v) for v in c), width=max(1.5, 0.3 * z), alpha=0.85 * a, blur=1.0)
        segs = []
        for i in range(6):
            v = (i / 6.0 + age * 0.02) % 1.0
            yy = y0s + (y1s - y0s) * (0.12 + 0.76 * v)
            ln = 0.25 + 0.6 * ((i * 37 + int(age * 0.08 + i)) % 7) / 7.0
            segs.append(np.array([(x0s + (x1s - x0s) * 0.08, yy), (x0s + (x1s - x0s) * (0.08 + 0.8 * ln), yy)], np.float32))
        line_mask_draw(dst, segs, tuple(float(v) for v in c), width=max(1.0, 0.18 * z), alpha=0.75 * a, blur=0.0)
        bx, by = P(-37 + 12 * vo, 39.5)
        X2._sglow(dst, bx, by, 2.2 * z, None, _hx(orange) if vo > 0.5 else _hx(rouge), 0.8 * a, p=1.4)


@_fx.fx('r_s27_dispositif')
def _dispositif(dst, cam, age, dur, seed, p):
    """LE DISPOSITIF : capsule de métal et de verre qui contient une immense énergie (lueur cyan qui pulse, petits arcs).
    p : x, y (centre), alpha, flotte (0/1 : il flotte dans le caisson), taille."""
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    age = float(age); z = cam.z; k = float(p.get('taille', 1.0))
    x = float(p['x']); y = float(p['y']) + float(p.get('flotte', 0.0)) * 1.2 * math.sin(age * 0.07)

    def P(u, v): return cam.w2s(x + u * k, y + v * k)

    def R(u0, v0, u1, v1): return np.array([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], np.float32)
    pu = 0.75 + 0.25 * math.sin(age * 0.21) + 0.08 * math.sin(age * 0.77)
    sx, sy = P(0, 0)
    cy_ = X2._c3('cyan')
    X2._sglow(dst, sx, sy, 12.0 * k * z, None, cy_, 0.42 * al * pu, p=1.6)
    fill_poly(dst, R(-2.4, -3.4, 2.4, 3.4), _hx('#c8f6ff'), 0.95 * al)
    X2._sglow(dst, sx, sy, 3.0 * k * z, 4.6 * k * z, (255, 255, 255), 0.95 * al * pu, p=1.3)
    X2._sglow(dst, sx, sy, 5.0 * k * z, 7.0 * k * z, cy_, 0.7 * al * pu, p=1.4)
    for q, c in ((R(-3.1, 3.2, 3.1, 5.4), '#2a2f38'), (R(-3.1, -5.4, 3.1, -3.2), '#2a2f38'), (R(-3.4, -0.45, 3.4, 0.45), '#c88a1a')):
        fill_poly(dst, q, _hx(c), al)
        line_mask_draw(dst, [np.vstack([q, q[:1]])], (14, 12, 10), width=max(1.0, 0.13 * z * k), alpha=0.8 * al, blur=0.0, additive=False)
    fill_poly(dst, R(-3.1, 4.9, 3.1, 5.4), (255, 255, 255), 0.25 * al)
    r = np.random.default_rng(int(age // 3) * 7 + seed)                                       # petits arcs d'énergie
    segs = []
    for _ in range(2):
        a0 = r.uniform(0, 2 * math.pi); pts = [(0.0, 0.0)]
        for j in range(1, 4):
            rr = 2.2 + 2.0 * j
            pts.append((rr * math.cos(a0) + r.uniform(-1.2, 1.2), rr * math.sin(a0) + r.uniform(-1.2, 1.2)))
        segs.append(np.array([P(u, v) for u, v in pts], np.float32))
    line_mask_draw(dst, segs, tuple(float(v) for v in cy_), width=max(1.0, 0.22 * z * k), alpha=0.55 * al * pu, blur=0.6, additive=True)


def _wtext(dst, cam, txt, u, v, taille, fill, anchor='lm', alpha=1.0):
    px = taille * cam.z
    if px < 5 or alpha <= 0.02: return
    sx, sy = cam.w2s(u, v)
    ui.put_text(dst, txt, sx, sy, 'mont', 48, fill, anchor=anchor, alpha=alpha, scale=px / 48.0 * 1.25)


@_fx.fx('r_s27_tableau')
def _tableau(dst, cam, age, dur, seed, p):
    """TABLEAU BLANC couvert de schémas (flashback) : le caisson et son noyau, le relais, une courbe qui crève la limite."""
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    z = cam.z; x0 = float(p['x'])

    def P(u, v): return cam.w2s(x0 + u, v)

    def R(u0, v0, u1, v1): return np.array([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], np.float32)
    bleu, rouge, noir = (216, 91, 42), (44, 48, 216), (34, 34, 34)
    fill_poly(dst, np.array([P(40 * math.cos(t), 2.0 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], np.float32),
              (0, 0, 0), 0.3 * al, blur=2.0)
    line_mask_draw(dst, [np.array([P(-31, 0), P(-29, 14)], np.float32), np.array([P(31, 0), P(29, 14)], np.float32)], (70, 74, 80),
                   width=max(1.5, 1.1 * z), alpha=al, blur=0.0, additive=False)
    fill_poly(dst, R(-38, 13, 38, 53), _hx('#8a9098'), al)
    fill_poly(dst, R(-36.6, 14.4, 36.6, 51.6), _hx('#eef1f3'), al)
    fill_poly(dst, R(-36.6, 46, 36.6, 51.6), (255, 255, 255), 0.25 * al)
    fill_poly(dst, R(-36, 12.2, 36, 13.6), _hx('#5a6068'), al)                                 # rebord à feutres
    w = max(1.0, 0.28 * z)
    q = R(-31, 20, -17, 40)                                                                    # le caisson
    line_mask_draw(dst, [np.vstack([q, q[:1]])], noir, width=w, alpha=0.9 * al, blur=0.0, additive=False)
    circ = np.array([P(-24 + 3.0 * math.cos(t), 31 + 3.0 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18)], np.float32)
    line_mask_draw(dst, [circ], bleu, width=w, alpha=0.95 * al, blur=0.0, additive=False)
    line_mask_draw(dst, [np.array([P(-24, 22), P(-24, 17), P(-31, 17)], np.float32)], bleu, width=w, alpha=0.9 * al, blur=0.0, additive=False)
    line_mask_draw(dst, [np.array([P(-15, 30), P(-5, 30)], np.float32), np.array([P(-7.5, 32), P(-5, 30), P(-7.5, 28)], np.float32)],
                   noir, width=w, alpha=0.9 * al, blur=0.0, additive=False)
    line_mask_draw(dst, [np.array([P(-2, 42), P(-2, 18), P(33, 18)], np.float32)], noir, width=w, alpha=0.9 * al, blur=0.0, additive=False)
    segs = [np.array([P(-2 + 4 * i, 32), P(0 + 4 * i, 32)], np.float32) for i in range(9)]
    line_mask_draw(dst, segs, rouge, width=w, alpha=0.95 * al, blur=0.0, additive=False)
    courbe = np.array([P(u, v) for u, v in ((0, 20), (7, 22.5), (13, 26), (19, 31), (24, 37), (29, 42.5), (32, 45))], np.float32)
    line_mask_draw(dst, [courbe], bleu, width=w * 1.2, alpha=0.95 * al, blur=0.0, additive=False)
    _wtext(dst, cam, 'ANTI-RAID', -31, 47.5, 3.4, '#2a5bd8', alpha=al)
    _wtext(dst, cam, 'LIMITE', 14, 34.8, 2.4, '#d8302c', alpha=al)
    _wtext(dst, cam, 'RELAIS', -31, 15.6, 2.2, '#222222', alpha=al)
    _wtext(dst, cam, '?', -21, 37.0, 3.0, '#d8302c', alpha=al)


_VIG = {}


@_fx.fx('r_s27_souvenir')
def _souvenir(dst, cam, age, dur, seed, p):
    """SOUVENIR (plein écran, couche 'top') : sépia CLAIR, noirs relevés, bords blanchis et flous comme une mémoire."""
    import cv2
    a = float(p.get('force', 0.6)) * min(1.0, (float(age) + 1.0) / 8.0)
    h, w = dst.shape[:2]
    m = _VIG.get((h, w))
    if m is None:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
        m = np.clip((r - 0.42) / 0.58, 0.0, 1.0) ** 1.5
        m = cv2.GaussianBlur(m, (0, 0), 30)[..., None].astype(np.float32)
        _VIG[(h, w)] = m
    f = dst.astype(np.float32)
    sep = cv2.transform(f, SEPIA)
    out = f * (1.0 - a) + sep * a
    out = out * (1.0 - 0.14 * a / 0.6) + 32.0 * a / 0.6
    v = m * (0.6 * a / 0.6)
    out = out * (1.0 - v) + 238.0 * v
    np.clip(out, 0, 255, out=out)
    dst[:] = out.astype(np.uint8)


def _tache(D, nom):
    """arrête une tâche de fond lancée par le combat (par le nom de son générateur)"""
    for t in D.tasks:
        if t.alive and getattr(getattr(t.gen, 'gi_code', None), 'co_name', '') == nom: t.alive = False


def suite(D, S, F, A):
    """#14–50 : générateur, à enchaîner après `combat`."""
    E, Dk, T, Ch, Z = A['evan'], A['darky'], A['sasaki'], A['chann'], A['erzo']
    M1, M2, M3 = A['metallix']
    cles = A['cles']
    D.mark('fin_combat')

    def sfx(nom, vol=0.6, **kw):
        return kit.sfx(D, nom, vol, **kw)

    def main_de(a):
        lr, lh = a.sh.lead_point(a.gk, a.faces, a.air)
        return a.x + a.face * (lr - 1.0), a.y + lh

    def marche(a, x1, vit=1.3, anim='marche', fps=12, fin=None, face_fin=None, pas=True):
        """marche jusqu'à x1 (tâche) ; vit en unités / image"""
        kit._annule_triche(D)
        n = max(1, int(abs(x1 - a.x) / vit))

        def g():
            a.face = 1 if x1 >= a.x else -1
            a.play(anim, fps=fps, loop='loop')
            x0 = a.x
            for i in range(1, n + 1):
                a.x = x0 + (x1 - x0) * i / float(n)
                if pas and i % 10 == 5: sfx('combat/pas/pas_baskets_0%d' % (1 + (i // 10) % 4), 0.18, at=a)
                yield 1
            if face_fin: a.face = face_fin
            if fin: a.pose(fin)
        return S.act(a, g())

    def ronron():
        while True:
            sfx('tech/machines/serveur_nas_en_marche_01', 0.16, dur=19.6, fi=0.6, fo=0.6)
            yield 582

    # ============================================================ #14 : l'alarme se tait, la lumière revient ; Evan apparaît devant Chann
    _tache(D, 'ambiance'); _tache(D, 'veille_degats')
    for ev in D.audio:                                       # l'alarme en cours s'arrête net
        if 'alarme_evacuation' in ev.get('name', '') and ev['f'] + ev.get('dur', 9.6) * 30 > D.f:
            ev['dur'] = max(0.1, (D.f + 6 - ev['f']) / 30.0); ev['fo'] = 0.2
    sfx('tech/machines/disjoncteur_rearmement_01', 0.7); sfx('tech/machines/gros_interrupteur_industriel_02', 0.5, f=D.f + 10)
    D.go(ronron(), 'real')
    moves.mix_to(S, decor2.variante('ecole_int', 'int_neon', 'salle'), 1.0, 40)
    cles.extend([(D.f, -3.0), (D.f + 60, -8.0)])
    E.look(Ch.x); E.pose('neutre_profil')
    yield 24
    E.trail_n = 4; E.trail_alpha = 0.5; E.trail_step = 1
    E.play('sprint', fps=30, loop='loop'); sfx('combat/whoosh/dash_ultra_rapide_02', 0.7, at=E)
    yield from D.move(E, x=E.x + 260.0, dur=7, e='in')
    E.visible = False; E.trail_n = 0
    yield 16
    # coupe : Chann au pied des baies (triche de profondeur : au fond, elle serait floue et minuscule)
    decor2.pose(D, 'ecole_int', lumiere='int_neon', etat='salle')
    Ch.d = 0.0; Ch.x = 330.0; Ch.face = -1; Ch.pose('assise'); Ch.air = False; Ch.y = 0.0
    T.visible = False; M3.visible = False
    kit.plan_large(D, 300.0, z=6.5, pieds=0.84, hc=40.0, duree=110, pousse=1.03)
    sfx('puissance/electricite/gresillement_01', 0.25, at=Ch, dur=2.0, fo=0.6)
    yield 26
    E.visible = True; E.d = 0.0; E.y = 0.0; E.face = 1; E.warp(130.0, 0.0)
    E.trail_n = 5; E.trail_alpha = 0.55; E.trail_step = 1; E.play('sprint', fps=30, loop='loop')
    sfx('combat/whoosh/dash_ultra_rapide_04', 0.8, at=E)
    for i in range(6):
        xa = E.x; E.x += 25.0
        D.fx('r_trainee', 8, 'over', x=xa, y=E.y + 15.0, x2=E.x, y2=E.y + 15.0, l=6.0, couleur='bleu', alpha=0.8, fadeout=4.0)
        yield 1
    E.trail_n = 0; E.play('derape', fps=20, loop='once'); sfx('combat/pas/atterrissage_beton_01', 0.5, at=E)
    D.fx('r_poussiere', 26, 'over', x=E.x + 8.0, y=1.0, n=8, taille=3.0, couleur='beton', dir=150, ouverture=40, vitesse=0.8,
         montee=0.2, alpha=0.5)
    yield from D.move(E, x=290.0, dur=7, e='out')
    E.pose('accroupi')
    sfx('combat/whoosh/whoosh_tissu_01', 0.3, at=E)
    yield 18
    # ============================================================ #15–16
    kit.plan_a_deux(D, E, Ch, duree=200, remplir=0.62)
    yield 8
    yield from F.L(15)
    kit.gros_plan(D, Ch, taille=0.6, tete=0.24, duree=160)          # assise : cadre plus large, tête entière
    yield from F.L(16, pose='assise')
    yield 12
    # ============================================================ #17 : Evan l'aide à se relever
    kit.plan_a_deux(D, E, Ch, duree=140, remplir=0.62)
    E.play('se_releve_genou', fps=14, loop='once')
    yield 14
    E.pose('tend_la_main'); sfx('combat/whoosh/whoosh_tissu_02', 0.3, at=E)
    yield 16
    Ch.play('se_releve', fps=9, loop='once'); sfx('combat/whoosh/whoosh_vetement_01', 0.3, at=Ch)
    yield 22
    Ch.pose('neutre'); E.pose('neutre_profil')
    yield 18
    # ============================================================ #18–19
    kit.champ(D, E, Ch, duree=150)
    yield from F.L(18)
    kit.champ(D, Ch, E, duree=170)
    yield from F.L(19, pose='triste', apres='neutre')
    yield 14
    # ============================================================ #20 : la salle secrète, le dispositif dans le caisson
    kit.plan_a_deux(D, E, Ch, duree=60, remplir=0.6)
    Ch.face = 1; marche(Ch, Ch.x + 120.0, vit=1.4)
    yield 10
    E.face = 1; marche(E, E.x + 110.0, vit=1.4)
    yield 40
    sfx('ambiance/portes/porte_ouverture_01', 0.45, start=0.2, dur=1.6, fo=0.4); sfx('tech/servos/verin_pneumatique_02', 0.5, f=D.f + 6)
    yield 24
    # la salle secrète : lumière cyan, le caisson au centre
    decor2.pose(D, 'ecole_int', lumiere='int_cyan', etat='salle')
    D.mark('salle_secrete')
    cais = D.fx('r_s27_caisson', 100000, 'under', x=XS, d=DC, alpha=1.0); cais['keep'] = True
    dev_in = D.fx('r_s27_dispositif', 100000, 'under', x=XS, y=YD, d=DC, alpha=1.0, flotte=1.0); dev_in['keep'] = True
    dev_out = D.fx('r_s27_dispositif', 100000, 'over', x=XS, y=YD, alpha=0.0); dev_out['keep'] = True
    tenu = dict(a=None)

    def suit_dispositif():
        while True:
            h = tenu['a']
            if h is not None:
                hx_, hy_ = main_de(h)
                D.fx_set(dev_out, x=hx_ + h.face * 1.5, y=hy_ + 0.5, alpha=1.0 if h.visible else 0.0, d=0.0)
            yield 1
    D.go(suit_dispositif(), 'act')

    def hum():
        while True:
            sfx('puissance/electricite/bourdonnement_ht_01', 0.13, at=XS, dur=9.8, fi=0.5, fo=0.5)
            yield 290
    D.go(hum(), 'real')
    S.halt(Ch); S.halt(E)
    Ch.warp(XS - 250.0, 0.0); E.warp(XS - 218.0, 0.0); Ch.face = E.face = 1
    kit.plan_large(D, XS - 40.0, z=4.6, pieds=0.82, hc=40.0, duree=160, pousse=1.04)
    marche(E, XS - 62.0, vit=1.45); marche(Ch, XS - 108.0, vit=1.45)
    yield 104
    E.pose('neutre_profil'); Ch.pose('neutre')
    E.face = Ch.face = 1
    yield 20
    # le dispositif, en insert (lente poussée)
    zi = 13.0
    kit.plan_large(D, XS, z=zi, pieds=0.5 + 33.0 * zi / 1080.0, hc=34.0, duree=110, pousse=1.06)
    sfx('puissance/teleportation/magie_resonance_02', 0.25, dur=4.0, fi=0.4, fo=1.2)
    yield 78
    kit.gros_plan(D, E, duree=70, pousse=1.04)
    yield 46
    # ============================================================ #21–27 : FLASHBACK (quelque temps auparavant)
    D.mark('flash_in')
    D.flash(8, alpha=0.9); sfx('puissance/teleportation/magie_scintille_03', 0.35)
    decor2.pose(D, 'ecole_int', lumiere='int_soir', etat='salle')
    deg = D.bg.get('r2dg', ()); D.bg['r2dg'] = ()
    D.fx_set(cais, alpha=0.0); D.fx_set(dev_in, alpha=0.0)
    tab = D.fx('r_s27_tableau', 100000, 'under', x=XS, d=24.0, alpha=1.0); tab['keep'] = True
    souv = D.fx('r_s27_souvenir', 100000, 'top', force=0.6); souv['keep'] = True
    Z.visible = True; Z.d = 0.0
    Z.warp(XS - 84.0, 0.0); Z.face = 1; Z.pose('neutre_3_4_calme')
    E.warp(XS - 46.0, 0.0); E.face = 1; E.pose('neutre_profil')
    Ch.warp(XS + 46.0, 0.0); Ch.face = -1; Ch.pose('neutre')
    kit.plan_groupe(D, Z, E, Ch, duree=110, pousse=1.03)
    F.info('', 'Quelque temps auparavant', style='neutre', pos='haut', dur=96)
    cles.extend([(D.f - 6, -8.0), (D.f + 10, -40.0)])
    yield 56
    kit.gros_plan(D, Z, duree=150)
    yield from F.L(23, pose='explique_bras_ouverts', apres='neutre_3_4_calme')
    kit.plan_a_deux(D, Ch, E, duree=220, remplir=0.62)
    yield from F.L(24, pose='pointe', apres='neutre')
    kit.gros_plan(D, E, duree=90)
    yield 10
    yield from F.L(25, pose='bras_croises')
    yield 8
    kit.gros_plan(D, Ch, duree=140)
    yield from F.L(26, pose='gene', apres='neutre')
    kit.plan_groupe(D, Z, E, Ch, duree=60, pousse=1.02)
    Z.pose('blase_yeux_mi_clos'); E.pose('gene')
    yield 44
    # ============================================================ #27 : retour à la réalité
    D.mark('flash_out')
    D.flash(8, alpha=0.9); sfx('puissance/teleportation/magie_scintille_03', 0.3)
    D.stop_fx(souv, 0); souv['keep'] = False; D.stop_fx(tab, 0); tab['keep'] = False
    decor2.pose(D, 'ecole_int', lumiere='int_cyan', etat='salle'); D.bg['r2dg'] = deg
    D.fx_set(cais, alpha=1.0); D.fx_set(dev_in, alpha=1.0)
    Z.visible = False
    E.warp(XS - 62.0, 0.0); E.face = 1; E.pose('neutre_profil')
    Ch.warp(XS - 108.0, 0.0); Ch.face = 1; Ch.pose('neutre')
    cles.extend([(D.f, -40.0), (D.f + 30, -9.0)])
    kit.gros_plan(D, E, duree=60, pousse=1.03)
    yield 40
    # ============================================================ #28 : Evan s'approche du dispositif
    kit.plan_large(D, XS - 50.0, z=7.0, pieds=0.84, hc=40.0, duree=110, pousse=1.03)
    E.pose('tend_la_main'); lr = E.sh.lead_point(E.gk, E.faces, E.air)[0]
    xe = XS - 12.5 - lr
    E.pose('neutre_profil')
    marche(E, xe, vit=0.9, fps=9)
    yield int(abs(xe - E.x) / 0.9) + 12
    E.pose('neutre_profil')
    yield 10
    # ============================================================ #29–33 : le débat
    kit.champ(D, Ch, E, duree=200)
    E.face = 1                                                     # il reste tourné vers le dispositif : elle parle à son dos
    yield from F.L(29, pose='main_tendue', apres='neutre')
    kit.gros_plan(D, E, duree=110)
    yield 8
    yield from F.L(30, pose='tete_baissee', apres='neutre_profil')
    kit.champ(D, Ch, E, duree=200)
    E.face = 1
    yield from F.L(31, pose='doigt_leve', apres='neutre')
    kit.champ(D, E, Ch, duree=180)
    yield 10
    yield from F.L(32)
    kit.gros_plan(D, Ch, duree=110)
    yield from F.L(33, pose='choc', apres='triste')
    yield 16
    # ============================================================ #34–37 : la main sur le caisson
    E.face = 1
    kit.plan_large(D, XS - 18.0, z=11.0, pieds=0.5 + 30.0 * 11.0 / 1080.0, hc=30.0, duree=80, pousse=1.05)
    yield 10
    E.pose('tend_la_main'); sfx('combat/whoosh/whoosh_tissu_03', 0.25, at=E); sfx('tech/clavier/clic_bouton_01', 0.15, at=E)
    yield 50
    kit.gros_plan(D, E, duree=200, pousse=1.04)
    yield from F.L(35, pose='tend_la_main', apres='tend_la_main')
    yield 12
    kit.plan_a_deux(D, E, Ch, duree=70, remplir=0.6)              # #36 : il la regarde
    E.look(Ch); E.pose('neutre_profil')
    yield 50
    kit.champ(D, E, Ch, duree=170)
    yield from F.L(37, geste='parle_main_poitrine', apres='neutre_profil')
    # ============================================================ #38 : Chann hésite longuement, puis ouvre le caisson
    kit.gros_plan(D, Ch, duree=130, pousse=1.05)
    Ch.pose('triste')
    sfx('ambiance/coeur/battement_coeur_lent_01', 0.22, dur=3.6, fo=1.0)
    yield 80
    Ch.pose('timide')
    yield 34
    kit.plan_large(D, XS - 20.0, z=5.6, pieds=0.84, hc=40.0, duree=200, pousse=1.03)
    E.face = 1; marche(E, XS + 32.0, vit=1.5, fin='neutre_profil', face_fin=-1)
    yield 22
    marche(Ch, XS - 28.0, vit=1.5, fin='main_tendue', face_fin=1)
    yield int(80 / 1.5) + 6
    Ch.face = 1; Ch.pose('main_tendue')
    sfx('tech/clavier/bouton_interface_03', 0.4, at=Ch); sfx('tech/bips/gache_electrique_01', 0.45, f=D.f + 6)
    yield 10
    sfx('tech/servos/verin_pneumatique_01', 0.6, at=XS)
    for i in range(1, 25):
        D.fx_set(cais, ouvert=ease(i / 24.0, 'io'))
        if i == 6:
            D.fx('r_poussiere', 60, 'under', x=XS, y=22.0, d=DC - 1.0, n=10, taille=3.5, couleur='fumee', dir=270, ouverture=120,
                 vitesse=0.5, montee=-0.1, alpha=0.4)
        yield 1
    yield 14
    # ============================================================ #39–40 : réglages ; Darky et Sasaki arrivent
    kit.champ(D, Ch, E, duree=160)
    yield from F.L(39, pose='main_tendue', apres='main_tendue')
    Ch.face = 1
    kit.plan_large(D, XS - 70.0, z=4.6, pieds=0.84, hc=40.0, duree=230, pousse=1.03)
    sfx('tech/clavier/clavier_rapide_02', 0.4, at=Ch, dur=4.5, fo=0.5)
    for i in range(1, 13):
        D.fx_set(cais, ecran=i / 12.0)
        yield 1
    Ch.play('parle_main_tendue', fps=6, loop='loop')
    Dk.visible = True; Dk.d = 0.0; Dk.y = 0.0; Dk.rot = 0.0; Dk.warp(XS - 285.0, 0.0)
    T.visible = True; T.d = 0.0; T.y = 0.0; T.rot = 0.0; T.warp(XS - 250.0, 0.0)
    S.halt(Dk); S.halt(T)
    marche(Dk, XS - 150.0, vit=1.35, anim='marche_mains_jointes', fps=10, fin='neutre', face_fin=1)
    marche(T, XS - 108.0, vit=1.35, anim='marche', fps=12, fin='neutre_profil', face_fin=1)
    yield 112
    Ch.pose('main_tendue')
    Dk.pose('neutre'); T.pose('neutre_profil'); Dk.face = T.face = 1
    yield 8
    # ============================================================ #41–42
    kit.champ(D, T, Ch, duree=140)
    yield from F.L(41, pose='idee_index_leve_parle', apres='neutre_profil')
    Ch.face = -1                                                   # vers Sasaki et le relais (à sa gauche)
    kit.gros_plan(D, Ch, duree=180)
    yield from F.L(42, pose='pointe', apres='neutre')
    Ch.face = 1; Ch.pose('main_tendue')
    # ============================================================ #43 : Sasaki branche son énergie sur le relais ; voyant rouge -> orange
    kit.plan_large(D, XS - 60.0, z=6.2, pieds=0.84, hc=40.0, duree=190, pousse=1.03)
    marche(T, XS + RU - 15.0, vit=1.0, anim='marche', fps=10, fin='accroupi_main_levee', face_fin=1)
    yield int(abs(XS + RU - 15.0 - T.x) / 1.0) + 8
    T.pose('accroupi_main_levee'); sfx('tech/machines/debranchement_prise_02', 0.4, at=T)
    yield 12
    sfx('puissance/charge/montee_puissance_03', 0.45, at=T); sfx('puissance/electricite/arc_continu_01', 0.25, at=T, dur=2.6, fo=0.6)
    hx_, hy_ = main_de(T)
    D.fx('r_eclair', 60, 'over', x=hx_ + 2.0, y=hy_, r=7.0, n=3, couleur='or')
    for i in range(1, 31):
        D.fx_set(cais, relais=i / 30.0)
        yield 1
    kit.plan_large(D, XS, z=16.0, pieds=0.5 + 15.0 * 16.0 / 1080.0, hc=14.0, duree=70, pousse=1.05)   # insert : le voyant
    yield 14
    sfx('puissance/electricite/disjoncteur_02', 0.45, at=XS)
    for i in range(1, 13):
        D.fx_set(cais, voyant=i / 12.0)
        yield 1
    sfx('tech/notifications/ding_instrument_01', 0.35)
    yield 30
    # ============================================================ #44 : « Activation d'urgence disponible. »
    kit.plan_groupe(D, Dk, T, Ch, E, duree=150, pousse=1.02)
    F.info('ANTI-RAID', "Activation d'urgence disponible.", style='#f0a020', pos='haut', dur=130)
    sfx('tech/notifications/carillon_instrument_01', 0.3)
    yield 62
    T.pose('neutre_profil')
    # ============================================================ #45 : Chann récupère le dispositif et le tend à Evan
    kit.plan_a_deux(D, Ch, E, duree=150, remplir=0.62)
    Ch.face = 1; Ch.pose('main_tendue')
    yield 12
    x0, y0 = XS, YD; hx_, hy_ = main_de(Ch)
    D.fx_set(dev_in, alpha=0.0); D.fx_set(dev_out, alpha=1.0, x=x0, y=y0, d=DC)
    sfx('puissance/teleportation/magie_scintille_05', 0.35, at=XS)
    for i in range(1, 17):
        u = ease(i / 16.0, 'io')
        D.fx_set(dev_out, x=x0 + (hx_ + 1.5 - x0) * u, y=y0 + (hy_ + 0.5 - y0) * u, d=DC * (1.0 - u))
        yield 1
    tenu['a'] = Ch
    yield 10
    Ch.face = 1
    marche(Ch, Ch.x + 18.0, vit=0.8, fps=9, fin='main_tendue', face_fin=1)
    yield 30
    # ============================================================ #46–49
    kit.champ(D, Ch, E, duree=220)
    yield from F.L(46, pose='main_tendue', apres='main_tendue')
    kit.champ(D, E, Ch, duree=110)
    yield from F.L(47, pose='pret_poings', apres='neutre_profil')
    kit.champ(D, Dk, E, duree=120)
    yield from F.L(48, pose='pointe_du_doigt', apres='neutre')
    kit.champ(D, E, Dk, duree=120)
    yield from F.L(49, pose='pouce_leve', apres='neutre_profil')
    # ============================================================ #50 : Evan récupère le dispositif et repart en courant
    kit.plan_a_deux(D, Ch, E, duree=150, remplir=0.62)
    marche(E, Ch.x + 30.0, vit=0.8, fps=9, fin='tend_la_main', face_fin=-1)
    yield int(abs(E.x - Ch.x - 30.0) / 0.8) + 4
    E.face = -1; E.pose('tend_la_main')
    yield 8
    tenu['a'] = None; (cx_, cy_), (ex_, ey_) = main_de(Ch), main_de(E)
    sfx('combat/whoosh/whoosh_tissu_01', 0.3, at=E)
    for i in range(1, 9):
        u = ease(i / 8.0, 'io')
        D.fx_set(dev_out, x=cx_ + 1.5 + (ex_ - 1.5 - cx_ - 1.5) * u, y=cy_ + 0.5 + (ey_ - cy_) * u)
        yield 1
    tenu['a'] = E; Ch.pose('neutre')
    yield 16
    E.face = 1; E.pose('neutre_profil')
    yield 10
    kit.plan_large(D, XS + 60.0, z=4.4, pieds=0.84, hc=40.0, duree=90, pousse=1.02)
    cles.extend([(D.f, -9.0), (D.f + 20, -3.0)])
    E.play('demarrage_super_vitesse', fps=18, loop='once'); sfx('combat/pas/course_beton_01', 0.4, at=E)
    yield 9
    E.trail_n = 5; E.trail_alpha = 0.55; E.trail_step = 1; E.play('sprint', fps=30, loop='loop')
    sfx('combat/whoosh/dash_ultra_rapide_05', 0.8, at=E); sfx('puissance/grondements/passage_rapide_01', 0.6, at=E)
    decor2.choc(D, E.x, 10.0, 0.4)
    for i in range(14):
        xa = E.x; E.x += 9.0 + 4.0 * i
        D.fx('r_trainee', 9, 'over', x=xa, y=E.y + 15.0, x2=E.x, y2=E.y + 15.0, l=6.0, couleur='bleu', alpha=0.85, fadeout=4.0)
        if i % 3 == 0: D.fx('r_poussiere', 24, 'over', x=E.x - 10.0, y=1.0, n=5, taille=3.0, couleur='beton', dir=160, ouverture=30,
                            vitesse=0.7, montee=0.2, alpha=0.45)
        yield 1
    E.visible = False; E.trail_n = 0; tenu['a'] = None; D.fx_set(dev_out, alpha=0.0)
    D.fx('r_vent', 14, 'over', dir=0.0, n=16, alpha=0.3)
    for a in (Ch, Dk, T): a.face = 1
    Dk.pose('neutre'); T.pose('main_en_visiere'); Ch.pose('poing_leve')
    yield 56


def _decode(rel):
    import subprocess
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_s27(D, cles):
    """une seule piste : « Alert! Outsider! » sous le combat (fondu après) -> « Security Breach » dans la salle secrète
    (coupée par le flashback, reprise au retour, calée pour finir avec la scène)"""
    import glob
    m = D.marks; N = D.N
    fc, fs, fi, fo = m['fin_combat'], m['salle_secrete'], m['flash_in'], m['flash_out']
    nom = 's27_musique_v2_%d_%d_%d_%d_%d.wav' % (fc, fs, fi, fo, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's27_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's27_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        out = np.zeros((int((N + 90) / 30.0 * SR), 2), np.float32)

        def pose(src, s0, t0, dur, db, fi_, fo_):
            i0 = int(s0 * SR); n = int(dur * SR); j0 = int(t0 * SR)
            seg = src[i0:i0 + n].copy(); n = len(seg)
            if n <= 0 or j0 >= len(out): return
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi_ > 0:
                k = min(n, int(fi_ * SR)); g[:k] *= np.linspace(0, 1, k, dtype=np.float32)
            if fo_ > 0:
                k = min(n, int(fo_ * SR)); g[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
            n = min(n, len(out) - j0)
            out[j0:j0 + n] += seg[:n] * g[:n, None]
        A_ = _decode(MUSIQUE)
        pose(A_, DEBUT_MUSIQUE, 0.0, fc / 30.0 + 3.0, 0.0, 0.3, 3.0)
        B = _decode(MUS_B); lb = len(B) / SR
        d1 = (fi - fs) / 30.0 + 0.6
        pose(B, 0.0, fs / 30.0, d1, 4.0, 1.0, 1.0)
        d2 = (N - fo) / 30.0                                         # le retour est plus long que le morceau : la partie pleine
        tail = min(d2, 25.0); t_tail = fo / 30.0 + d2 - tail         # (15–45 s) en boucle fondue, puis la vraie fin du morceau
        t = fo / 30.0
        while t < t_tail - 0.5:
            L = min(30.0, t_tail + 1.5 - t)
            pose(B, 15.0, t, L, 4.0, 1.2 if t == fo / 30.0 else 1.5, 1.5)
            t += L - 1.5
        pose(B, lb - tail - 0.05, t_tail, tail, 4.0, 1.5 if d2 > tail else 1.2, 1.2)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.0, cles=sorted(cles), credit=CREDIT)


def build(duree=45.0, son=True):
    D, S = kit.scene(duree, vue='r2:ecole_int:couloir', lumiere=LUM)
    F = film2.Film(D, 27)
    A = acteurs(D, F)
    Z = F.acteur('Erzo', x=-9000.0, face=1, pose='neutre_3_4_calme'); Z.visible = False
    A['erzo'] = Z

    def main():
        yield from combat(D, S, F, A)
        yield from suite(D, S, F, A)
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    if son and 'flash_out' in D.marks and 'fin' in D.marks:
        musique_s27(D, A['cles'])
    else:
        kit.musique(D, MUSIQUE, debut_s=DEBUT_MUSIQUE, db=0.0, fondu_in=0.3, fondu_out=1.0, cles=sorted(A['cles']))
    return D


def build_juste():
    D = build(170.0, son=False)
    fin = D.marks.get('fin')
    return D if fin is None else build((fin + 2) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's27', workers=2, fondu=(6, 0))
