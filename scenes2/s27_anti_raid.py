"""s27 « L'anti-raid secret » — COMBAT 11 seulement (battements #0–13) : Darky et Sasaki retiennent trois Metallix restés
dans le serveur pendant que Chann termine l'anti-raid ; les robots sont bien plus forts qu'eux (règles de puissance : des
membres contre des unités en série). Un Metallix enfonce la porte sécurisée et projette Chann contre le mur, un autre casse
le canon de Sasaki… puis un ÉCLAIR BLEU traverse le couloir : Evan détruit les trois en un instant (noyau traversé, explosion,
et le dernier éjecté HORS DU BÂTIMENT jusque dans la cour, au ralenti). Le reste de la scène (dialogue #14–50) est fait par
l'équipe suivante, qui appelle `combat(D, S, F, A)` puis enchaîne.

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


def build(duree=45.0):
    D, S = kit.scene(duree, vue='r2:ecole_int:couloir', lumiere=LUM)
    F = film2.Film(D, 27)
    A = acteurs(D, F)

    def main():
        yield from combat(D, S, F, A)
        F.fin(sauf=[b['i'] for b in F.b if b['i'] not in PLAGE])
        D.mark('fin')
        yield D.N

    D.run(main())
    kit.musique(D, MUSIQUE, debut_s=DEBUT_MUSIQUE, db=0.0, fondu_in=0.3, fondu_out=1.0, cles=sorted(A['cles']))
    return D


def build_juste():
    D = build(45.0)
    fin = D.marks.get('fin')
    return D if fin is None else build((fin + 2) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's27', workers=2, fondu=(6, 0))
