"""s13 « Le dernier test » — scène ENTIÈRE (#0–66), au temple-académie : jour -> simulation détruite -> reconstitution.

  #0–8    rassemblement dans la cour, le Maître devant les fondateurs ; carte « RÔLE TEMPORAIRE : FONDATEUR. » (#7), auras dorées
  #9–18   la porte explose (état « simulation » du décor), énergie noire au sol ; Chronox sort de la fumée ; le Maître s'avance,
          Chronox se téléporte devant lui, rayon noir : le Maître se défait en pluie de pixels ; « UTILISATEUR SUPPRIMÉ. » (#18)
  #19–33  panique (portail qui échoue, rôle désactivé, fuite) ; Chronox marche vers les bâtiments, des membres fictifs se cachent
          près du mur ; Evan tremble : flash de 2 s (Snowdin ravagé, l'administrateur qui se défait en pixels) ; il serre les poings,
          se place entre Chronox et les bâtiments ; les fondateurs restent derrière
  #34–44  COMBAT 3 — fonction `combat(D, S, F, A)` (écrite par l'équipe combat, gardée telle quelle)
  #45–66  écran blanc ; la cour se reconstitue en pixels, Chronox s'efface, le Maître se reforme intact devant Evan, puis les
          autres fondateurs ; révélation ; #61 le Maître tourne lentement la tête ; #65 main tendue.

Musique (une seule piste composée, comme s01) : silence au rassemblement -> « They're Here » à l'explosion (menace) -> la musique du
combat (inchangée, mêmes repères) -> « Rise of Spirit » après l'écran blanc (révélation calme). Ambiance réelle : vent, oiseaux.

  python3 -I scenes2/s13_dernier_test.py [build | png [images…]]      -> out/film2/s13.mp4

Combat (équipe précédente) : avant `yield from combat(D, S, F, A)`, le décor posé est `temple` état `simulation` (lumière `jour`) ;
A = acteurs(D, F) (Evan entre Chronox et les bâtiments, Fondateurs 1 et 2 en retrait à gauche, deux membres fictifs accroupis
près du mur d'enceinte ; le Maître n'y est pas : il a été « supprimé » au #17). `A['cles']` reçoit les clés de musique (image, dB
relatifs) des répliques. À la sortie : flash BLANC plein écran qui monte puis tient (il enchaîne sur #45 « Écran blanc »).
"""
import os, sys, math, glob, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2, sprites, render, gfx, paths
from engine import fx as _fx
from engine.fx2 import _kf

PLAGE = range(34, 45)
MUSIQUE = 'assets/music/libres/05_bataille_epique/fight_them_until_we_cant.mp3'
COUL = combat2.COUL
BLANC = (255, 255, 255)


def acteurs(D, F, x=0.0):
    E = F.acteur('Evan', x=x - 330, face=1, pose='pret_poings')
    X = F.acteur('Chronox', x=x + 80, face=-1, pose='neutre')
    F1 = F.acteur('Fondateur 1', x=x - 930, face=1, d=40, pose='surpris_bras_leves_de_face')
    F2 = F.acteur('Fondateur 2', x=x - 990, face=1, d=90, pose='neutre_garde_profil')
    M1 = kit.acteur(D, 'fond4', x - 650, 1, 470, 'accroupi')                  # membres fictifs cachés près du mur
    M2 = kit.acteur(D, 'fond6', x - 590, 1, 490, 'se_protege_peur')
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    E.sh.add_anim('se_redresse_a_genoux', ['r56_5', 'r56_6', 'r54_0', 'r54_1', 'r54_2'], fps=7)
    E.sh.add_anim('releve_tete_genoux', ['r54_7', 'r54_8', 'r54_9', 'r54_10', 'r54_11', 'r54_12'], fps=7)   # à genoux, relève la tête
    return dict(evan=E, chronox=X, fond1=F1, fond2=F2, membres=[M1, M2], cles=[])


def regles(C, E, X):
    C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort',
                          'coup_de_pied_haut', 'balayette_glissee', 'rafale_de_poings'],
            coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee', 'coup_de_pied_haut'], lanceur='uppercut_pied_montant',
            smash='coup_en_pique', garde=('garde_bloque', 2), touche=('touche_leger', 1),
            projete=('touche_lourd_assis', 1), a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court',
            course='sprint', saut='saute', chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne',
            derape=('derape', 3), charge='charge_poings_serres', essouffle=('epuise_a_genoux', 2), scheme='blue')
    # Chronox (simulation) : sa garde est une paume levée, il glisse debout au lieu de déraper, il vole quand il le veut
    C.regle(X, coups_sol=['coup_de_poing', 'coup_court', 'griffe', 'paume_choc', 'double_paume', 'coup_de_pied',
                          'coup_de_pied_haut', 'coup_de_pied_tournant', 'coup_de_pied_lame'],
            coups_air=['coup_de_pied_aerien', 'coup_de_poing_2', 'griffe'], lanceur='coup_de_pied_haut',
            smash='coup_de_pied_aerien', garde='halte_paume', touche=('touche', 2), projete=('touche_lourd', 1),
            a_terre=('touche', 0), se_releve='atterrit_lourd_se_releve', repos='neutre', course='dash', saut='saute',
            chute='tombe', atterrit='atterrit', derape='neutre', charge='charge', rayon=('tir_paume', 3), essouffle='neutre',
            vol='vol_plane', scheme='purple')


def garde_fx(es):
    for e in (es if isinstance(es, (list, tuple)) else [es]):
        if isinstance(e, dict): e['keep'] = True
    return es


def intercepte(C, E, X, xi):
    """Chronox lui tourne le dos et tire une sphère noire sur les bâtiments où se cachent les membres ; Evan la dépasse
    (super-vitesse), se plante devant eux (en xi) et la renvoie vers le ciel d'un coup de pied montant : elle explose en l'air,
    loin de tout le monde."""
    D = C.D
    s = 1 if E.x >= xi else -1                                   # côté du combat par rapport aux bâtiments
    yield from C.teleport(X, x=E.x - s * 85, y=0.0)              # il passe devant Evan, côté bâtiments…
    X.face = -s                                                  # … et lui tourne le dos : il vise les membres cachés
    E.look(X)
    C.rig.meneur = X
    X.play('tir_paume', fps=12, loop='once')
    yield 7                                                      # r69_3 : le tir part de la paume
    bx0, by0 = C._bouche(X)
    C.son('tir', 0.9, at=X); decor2.lumiere(D, bx0, by0, COUL['purple'], 0.9, 130.0, 8)
    C.effet('choc', bx0, by0, 0.5, 'purple', 180.0 if s > 0 else 0.0)
    bal = garde_fx(D.fx('r_boule', 400, 'over', x=bx0, y=by0, r=9.0, couleur='violet', sombre=True, eclairs=1))
    n = 24
    st = dict(k=0, cible=[xi + s * 16.0, 22.0], suivi=False)

    def balle():
        for k in range(1, n + 1):
            u = k / n
            bx_, by_ = bx0 + (st['cible'][0] - bx0) * u, by0 + (st['cible'][1] - by0) * u
            D.fx_set(bal, x=bx_, y=by_)
            if st['suivi']: C.rig.interet(bx_, by_, 1.0)       # le cadre laisse voir la sphère qui arrive
            st['k'] = k
            yield 1
    kit.maintenant(D, balle())
    yield 3
    yield from C.teleport(E, x=xi, y=0.0)                        # il la dépasse et se plante devant les bâtiments
    E.face = s
    C.sujets(E, meneur=E); C.rig.serre = 0.66; st['suivi'] = True   # panoramique rapide jusqu'à lui (pas de coupe)
    E.pose('coup_de_pied_haut', 2); fx_, fy_ = C._bouche(E); E.pose('pret_poings')
    st['cible'][:] = [fx_, fy_]
    while st['k'] < n - 4: yield 1
    E.play('coup_de_pied_haut', fps=15, loop='once')
    while st['k'] < n: yield 1
    st['suivi'] = False
    hx, hy = st['cible']
    D.mark('s13_renvoi')
    ang = 62.0 if s > 0 else 118.0                               # renvoyée vers le haut, du côté du combat
    C.effet('choc', hx, hy, 1.3, 'purple', ang)
    C.effet('etincelles', hx, hy, 0.9, 'purple', ang)
    C.effet('onde', hx, hy, 0.9, 'purple')
    C.son('garde_l', 1.0, at=hx); C.son('coup4', 0.8, at=hx)
    C.rig.coup(0.0, 1.0, 0.7); decor2.choc(D, hx, hy, 0.6)
    ex, ey = hx + s * 150.0, hy + 105.0                         # assez haut pour être loin de tous, assez bas pour qu'on la voie

    def renvoi():
        for k in range(1, 13):
            u = k / 12.0
            bx_, by_ = hx + (ex - hx) * u, hy + (ey - hy) * u ** 0.85
            D.fx_set(bal, x=bx_, y=by_)
            C.rig.interet(bx_, by_, 2.0)                         # le cadre monte avec elle : l'explosion est à l'image
            yield 1
        D.stop_fx(bal, 1)
        C.explosion(ex, ey, 1.2, 'purple')
        C.rig.interet(ex, ey, 1.6)
        D.flash(3, alpha=0.3)
    kit.maintenant(D, renvoi())
    yield 18
    C._pose(E, 'guard')
    C.sujets(E, X); C.rig.serre = 1.0


def combat(D, S, F, A):
    """COMBAT 3 (#34–44). Générateur : `yield from combat(D, S, F, A)`."""
    E, X = A['evan'], A['chronox']
    F1, F2, MB = A['fond1'], A['fond2'], A.get('membres', [])
    cles = A.setdefault('cles', [])
    niv = [0.0]

    def musique(db, rampe=5):
        cles.extend([(max(0, D.f - rampe), niv[0]), (D.f + rampe, db)]); niv[0] = db
    E.d = X.d = 0.0; E.look(X); X.look(E)
    C = combat2.Combat(D, S, E, X, bornes=(-1750, 1750))
    C.poussiere = 'beton'; C.matiere = 'pierre'
    regles(C, E, X)
    C.sujets(E, X)
    xm = sum(m.x for m in MB) / len(MB) if MB else E.x - 300.0     # là où se cachent les membres

    # ---- #34 : il fonce — Chronox arrête le coup de pied d'une paume, sans bouger
    yield from C.ruee(E, X, 'coup_de_pied_haut', pw=3, res='block', pousse=0)
    # ---- #35 : les techniques de l'entraînement : il varie, il lit les coups, il repousse Chronox loin des bâtiments
    yield from C.combo(E, X, coups=['coup_de_poing', 'crochet_trainee', 'coup_de_pied', 'coup_de_poing_2', 'coup_de_pied_haut'],
                       pw=1, pw_fin=2, blocs=(0, 1, 2, 3), fin=dict(kind='recul', dist=40, dur=10, poussiere=True))
    yield from C.esquive(E, X, 'griffe', sens='arriere')
    yield from C.contre(E, X, 'balayette_glissee', pw=3, reaction=dict(kind='recul', dist=70, dur=12, poussiere=True))
    yield from C.homing(E, X, n=2, pw=2, fin=dict(kind='recul', dist=130, dur=16, poussiere=True))
    yield from C.retombe(E)
    # la sphère noire sur les bâtiments, renvoyée vers le ciel
    yield from intercepte(C, E, X, xm + 150.0)
    # Chronox plonge sur lui ; Evan feinte (dans son dos, puis de nouveau devant) et l'envoie au bout de la cour vide
    yield from C.ruee(X, E, 'coup_de_pied_lame', pw=3, res='block')
    yield from C.teleport(E, derriere=X)
    yield from C.esquive(E, X, 'griffe_sombre', sens='dos')
    yield from C.contre(E, X, 'coup_de_poing_fort', pw=3, reaction=dict(kind='recul', dist=24, dur=8), recup=2)
    D.mark('s13_lieu')
    yield from C.change_lieu(E, X, None, coup='coup_de_pied', pw=4, x=1300.0, fin='pieds', vx=42.0)
    yield from C.attendre(X, maxi=50)
    X.pose('neutre')

    # ---- #36 : malgré cela, Chronox le domine complètement
    yield from C.teleport(E, devant=X, ecart=170)
    yield from C.ruee(E, X, 'crochet_trainee', pw=3, res='block', pousse=0)
    yield from C.rafale(E, X, dur=30, fin='B')
    yield from C.combo(X, E, coups=['coup_court', 'griffe', 'coup_de_pied', 'paume_choc', 'coup_de_pied_tournant'], pw=1,
                       pw_fin=3, blocs=(0, 1), fin='recul')
    # ---- #37 : projeté au sol, loin, vers les bâtiments… il se relève ; Chronox le frappe encore : il retombe, plus durement
    D.mark('s13_projection')
    yield from C.projection(X, E, 'double_paume', pw=4, vx=46.0, fin='sol', ralenti=None)   # pas de ralenti : la distance suffit
    yield from C.attendre(E, maxi=140)
    yield from C.teleport(X, devant=E)
    yield from C.frappe(E, X, 'coup_de_poing_fort', pw=3, res='block', pousse=0, recup=2)
    yield from C.lanceur(X, E, 'coup_de_pied_haut', pw=3, hauteur=90.0)
    yield from C.smash(X, E, 'coup_de_pied_aerien', pw=5, ralenti='fort!', releve=False)  # le coup décisif
    yield from C.attendre(E, maxi=90)

    # ---- #38–40 : Chronox le toise ; Evan répond à genoux
    s = 1 if X.x >= E.x else -1                                   # côté de Chronox
    yield from C.epuise(X, E, dur=0, pose=False)
    C.camera(False); musique(-5.0)
    lo, hi = C.bornes if C.bornes else (-1750.0, 1750.0)

    def place(a, dx, d):
        a.warp(max(lo + 40, min(hi - 40, E.x - s * dx)), 0.0); a.d = float(d); a.face = s
    X.warp(max(lo, min(hi, E.x + s * 72)), 0.0); X.look(E)
    for a, dx, d in ((F1, 130, 30), (F2, 180, 70)): place(a, dx, d)    # ceux qu'il protège, juste derrière lui
    for a, dx, d in zip(MB, (225, 255), (140, 100)): place(a, dx, d)
    F1.pose('surpris_bras_leves_de_face'); F2.pose('neutre_garde_profil')
    yield from F.L(38, cadre='gros', pose='main_hanche')
    kit.gros_plan(D, E, taille=0.74, tete=0.17)                   # il est à genoux : tout le corps dans le cadre, pieds en bas
    E.look(X); E.play('se_redresse_a_genoux', loop='once')
    yield 26
    E.play('releve_tete_genoux', fps=7, loop='once')             # il relève la tête vers Chronox pour lui répondre
    yield from F.L(39)
    yield from F.L(40, cadre='gros', pose='haussement_epaules', apres='neutre')
    # ---- #41 : il se remet péniblement debout
    kit.plan_a_deux(D, E, X)
    E.play('se_releve_genou', fps=7, loop='once')
    yield 50
    E.pose('blesse_debout')
    yield 12
    # ---- #42
    yield from F.L(42, cadre='gros', pose='blesse_debout', apres='pret_poings')

    # ---- #43 : Chronox recule d'un bond et charge son rayon noir ; Evan écarte les bras devant ceux qui sont derrière lui
    musique(0.0)
    kit.plan_large(D, E.x + s * 10, z=3.6, pieds=0.82)
    C.effet('teleport', X.x, X.y + X.mid, 0.6, 'purple', 0.0, pieds=X.y, h=X.sh.stand_h, sens=1); C.son('tp_out', 0.7, at=X)
    X.visible = False
    yield 3
    X.warp(max(lo, min(hi, E.x + s * 215)), 0.0); X.look(E); X.visible = True
    C.effet('teleport', X.x, X.y + X.mid, 0.6, 'purple', 0.0, pieds=X.y, h=X.sh.stand_h, sens=-1); C.son('tp_in', 0.7, at=X)
    yield 6
    X.play('charge', fps=8, loop='once')
    au = garde_fx(C.aura(X, 'purple', 100000, 1.1))
    C.son('charge', 0.9, at=X, dur=6.0, fo=1.0); C.son('grondement', 0.7, at=X, dur=6.0, fo=1.0)
    yield 22
    X.pose('tir_paume', 2)                                       # paume levée vers lui
    bx, by = C._bouche(X)
    sph = garde_fx(D.fx('r_boule', 100000, 'over', x=bx, y=by, r=2.0, couleur='violet', sombre=True, aspire=16, eclairs=2))
    E.pose('charge_bras_ecartes', 2)                             # bras écartés : il fait écran

    def grossit(n):
        for k in range(1, n + 1):
            D.fx_set(sph, r=2.0 + 13.0 * (k / n) ** 0.7)
            if k % 16 == 0:
                C.effet('eclair', bx, by, 0.6, 'purple', 41.0 * k); decor2.lumiere(D, bx, by, COUL['purple'], 0.8, 160.0, 10)
            if k % 24 == 12: D.cam.shake(2 + 4 * k / n, 10)
            yield 1
    kit.maintenant(D, grossit(130))
    yield 20
    kit.gros_plan(D, E, taille=0.78)                             # bras écartés : il ne bougera pas
    yield 34
    F1.pose('peur_cri_de_face'); F2.pose('peur_tombe_a_la_renverse')
    kit.plan_groupe(D, F1, F2, *MB)                              # ceux qu'il protège
    yield 28
    kit.gros_plan(D, X)                                          # la sphère noire au bout de sa paume
    yield 30
    # ---- #44 : le rayon arrive
    kit.plan_large(D, E.x + s * 15, z=3.6, pieds=0.82)           # Evan au centre : Chronox d'un côté, ceux qu'il protège de l'autre
    yield 8
    X.pose('tir_paume', 3); D.mark('s13_rayon')
    hx = E.x + s * (E.sh.hw + 1.0); hy = E.y + 20.0
    ray = garde_fx(D.fx('r_faisceau', 100000, 'over', x0=bx, y0=by, x1=hx, y1=hy, largeur=20.0, couleur='sombre', sombre=True,
                        pousse=5))
    D.fx_set(sph, r=11.0)
    C.son('rayon', 1.0, at=hx, dur=2.0, fo=0.5); C.son('explosion3', 0.9, at=hx)
    decor2.lumiere(D, hx, hy, COUL['purple'], 0.8, 260.0, 60); decor2.choc(D, hx, 0.0, 0.9)
    yield 5
    D.flash(3, alpha=0.3); D.cam.shake(12, 30)
    for k in range(30):                                          # il encaisse, bras écartés, repoussé de quelques pas
        E.x -= s * 0.7; E.jit = 1.2
        hx = E.x + s * (E.sh.hw + 1.0)
        D.fx_set(ray, x1=hx)
        if k % 6 == 0:                                           # étincelles devant lui, poussière derrière : on le voit encaisser
            C.effet('etincelles', hx + s * 4, hy + (k % 3 - 1) * 6, 0.55, 'purple', 90.0 + s * 60.0)
        if k % 10 == 0:
            C.effet('poussiere', E.x - s * 26, 0, 0.3, sens=-s)
        if k == 14: musique(-40.0, rampe=10)
        yield 1
    D.fx('flash', 18, 'screen', color=BLANC, alpha=1.0, curve='in')
    yield 17
    D.fx('flash', 24, 'screen', color=BLANC, alpha=1.0, curve='hold')
    for e in list(au) + [sph, ray]: D.stop_fx(e, 0)
    yield 24
    C.fin()




# ================================================================================================ autour du combat (#0–33, #45–66)
MUS_MENACE = 'assets/music/libres/04_arrivee_mechant/theyre_here.mp3'
MUS_REVEL = 'assets/music/libres/08_espoir_remontee/rise_of_spirit.ogg'
CREDIT = ("« They're Here » by Eric Matyas www.soundimage.org (Soundimage, attribution DANS la vidéo) ; « Fight Them Until We "
          "Can't » par Zander Noriega (CC-BY 3.0, OpenGameArt) ; « Rise of Spirit » par Alexandr Zhelanov (CC-BY 3.0, OpenGameArt)")
OR = COUL['gold']
NORMAL = decor2.variante('temple', 'jour', 'normal')
SIMU = decor2.variante('temple', 'jour', 'simulation')

# ------------------------------------------------------------------ effets propres à la scène
_BL = {}


def _blocs(nom, fr, B, seed):
    """morceaux de B×B pixels du sprite (+ position relative, hasard) ; mis en cache"""
    k = (nom, fr.key, B, seed)
    if k in _BL: return _BL[k]
    src = fr.rgba; h, w = src.shape[:2]
    rs = np.random.RandomState(seed % (2 ** 31))
    out = []
    for by in range(0, h, B):
        for bx in range(0, w, B):
            t = src[by:by + B, bx:bx + B]
            if not (t[..., 3] > 0).any(): continue
            out.append(dict(by=by, bx=bx, t=t.copy(), v=by / max(1.0, h), r=rs.rand(), vx=rs.rand() - 0.5, vy=0.5 + rs.rand()))
    _BL[k] = out
    return out


@_fx.fx('s13_pixels')
def _fx_pixels(dst, cam, age, dur, seed, p):
    """le sprite (sheet, gk, faces, air, x, y, face) se DÉFAIT en carrés de pixels (prog 0 = intact … 1 = disparu) ou se REFAIT
    (prog qui descend de 1 à 0). Front de rupture lumineux (couleur `front`), carrés qui virent à `teinte` et s'en vont :
    sens = +1 vers le bas (pluie), -1 vers le haut (dispersion). Tout est fonction de l'âge (clés [(âge, prog)…])."""
    sh = sprites.sheet(p['sheet'])
    fr = sh.frame(p['gk'], p.get('faces'), p.get('air', False))
    u = float(_kf(p, 'prog', float(age), 0.0))
    if u >= 1.0: return
    h, w = fr.rgba.shape[:2]
    B = int(p.get('bloc', 2))
    bl = _blocs(p['sheet'], fr, B, int(p.get('graine', seed)))
    sens = float(p.get('sens', 1.0))
    V = 1.6 * h
    padx, pady = int(0.6 * V) + 4, int(1.2 * V) + 4
    cv_ = np.zeros((h + 2 * pady, w + 2 * padx, 4), np.uint8)
    front = np.array(p.get('front', (190, 245, 255)), np.float32)
    teinte = np.array(p.get('teinte', (120, 200, 255)), np.float32)
    for b in bl:
        thr = 0.06 + 0.55 * b['r'] + 0.28 * (b['v'] if sens > 0 else 1.0 - b['v'])
        t = b['t']; e = u - thr
        if e < 0:
            k = max(0.0, 1.0 - (-e) / 0.08) * 0.8
            if k > 0.01:
                t = t.copy(); c = t[..., :3].astype(np.float32); t[..., :3] = (c * (1 - k) + front * k).astype(np.uint8)
            y0, x0 = pady + b['by'], padx + b['bx']
        else:
            a = 1.0 - e * 2.6
            if a <= 0.02: continue
            mm = min(1.0, e * 6.0)
            t = t.copy(); c = t[..., :3].astype(np.float32); t[..., :3] = (c * (1 - mm) + teinte * mm).astype(np.uint8)
            t[..., 3] = (t[..., 3].astype(np.float32) * a).astype(np.uint8)
            x0 = padx + b['bx'] + int(round(e * V * 0.5 * b['vx']))
            y0 = pady + b['by'] + int(round(e * V * b['vy'] * sens))
        th, tw = t.shape[:2]
        if x0 < 0 or y0 < 0 or x0 + tw > cv_.shape[1] or y0 + th > cv_.shape[0]: continue
        reg = cv_[y0:y0 + th, x0:x0 + tw]
        np.copyto(reg, t, where=t[..., 3:4] > reg[..., 3:4])
    a = dict(x=float(p['x']), y=float(p['y']), face=p.get('face', 1), sx=sh.scale, sy=sh.scale)
    Mx = render.actor_matrix(cam, fr, a) @ np.array([[1, 0, -padx], [0, 1, -pady], [0, 0, 1.0]])
    gfx.warp_pm(dst, gfx.tint_sprite(cv_, alpha=float(p.get('alpha', 1.0))), Mx)


@_fx.fx('s13_blocs')
def _fx_blocs(dst, cam, age, dur, seed, p):
    """ÉCRAN qui se recompose par blocs : une couche (blanche) couvre l'image en carrés qui s'effacent un à un, du centre vers
    les bords (prog 0 = tout couvert … 1 = tout découvert) ; chaque carré qui part laisse un bref liseré coloré (pixels)."""
    u = float(_kf(p, 'prog', float(age), 0.0))
    if u >= 1.0: return
    Hh, Ww = dst.shape[:2]
    B = max(4, int(round(p.get('bloc', 54) * Ww / 1920.0)))
    ny, nx = -(-Hh // B), -(-Ww // B)
    rs = np.random.RandomState(int(seed) % (2 ** 31))
    yy, xx = np.mgrid[0:ny, 0:nx]
    rad = np.hypot((xx + 0.5) / nx - 0.5, ((yy + 0.5) / ny - 0.5) * 0.6) / 0.58
    thr = 0.62 * rs.rand(ny, nx) + 0.38 * rad
    cov = (u < thr).astype(np.float32)
    glo = np.clip(1.0 - (u - thr) / 0.07, 0, 1) * (u >= thr)
    up = lambda m: np.repeat(np.repeat(m, B, 0), B, 1)[:Hh, :Ww, None]
    cv, gl = up(cov), up(glo.astype(np.float32))
    col = np.array(p.get('couleur', (255, 255, 255)), np.float32)
    lis = np.array(p.get('lisere', (255, 230, 150)), np.float32)
    img = dst.astype(np.float32)
    img = img * (1 - cv) + col * cv
    img = img + lis * gl * 0.55
    dst[:] = np.clip(img, 0, 255).astype(np.uint8)


def garde(e):
    return garde_fx(e)


def aura(D, a, couleur=OR, niveau=0.7):
    """aura (couche dessous + reflet dessus) attachée au perso, gardée à travers les coupes ; -> liste d'effets"""
    h = a.sh.stand_h * (1.45 + 0.25 * niveau); it = min(1.5, 0.65 + 0.4 * niveau)
    pr = dict(h=h, l=h * 0.4, couleur=couleur, eclairs=0, fadein=10)
    return garde([D.fx('r_aura', 100000, 'under', attach=a, intensite=it, **pr),
                  D.fx('r_aura', 100000, 'over', attach=a, intensite=it * 0.6, devant=1.0, etincelles=0, **pr)])


def pixels(D, a, n, prog, sens=1.0, **kw):
    """a se défait / se refait en pixels (l'acteur est caché pendant l'effet) -> effet"""
    a.visible = False
    p = dict(sheet=a.char, gk=a.gk, faces=a.faces, air=a.air, x=a.x, y=a.y, face=a.face, prog=prog, sens=sens)
    if a.d: p['d'] = float(a.d)
    p.update(kw)
    return garde(D.fx('s13_pixels', n, 'over', **p))


def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_s13(D, cles):
    """une seule piste : « They're Here » (explosion -> début du combat) ; musique du combat (calée comme dans la séquence de
    combat : 0,7 s du morceau à l'image du face-à-face) ; « Rise of Spirit » (après l'écran blanc)"""
    m = D.marks; N = D.N
    f9, fc, fb, fr = m['m_explosion'], m['m_face'], m['m_blanc'], m['m_revel']
    nom = 's13_musique_%d_%d_%d_%d_%d.wav' % (f9, fc, fb, fr, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's13_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's13_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        out = np.zeros((int((N + 90) / 30.0 * SR), 2), np.float32)

        def pose(src, s0, t0, dur, db, fi, fo):
            i0 = int(s0 * SR); n = int(dur * SR); j0 = int(t0 * SR)
            seg = src[i0:i0 + n].copy(); n = len(seg)
            if n <= 0 or j0 >= len(out): return
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi > 0:
                k = min(n, int(fi * SR)); g[:k] *= np.linspace(0, 1, k, dtype=np.float32)
            if fo > 0:
                k = min(n, int(fo * SR)); g[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
            n = min(n, len(out) - j0)
            out[j0:j0 + n] += seg[:n] * g[:n, None]
        pose(_decode(MUS_MENACE), 0.0, f9 / 30.0, (fc - f9) / 30.0 + 0.6, 9.0, 0.2, 0.8)
        pose(_decode(MUSIQUE), 0.7, fc / 30.0, (fb - fc) / 30.0 + 0.3, -3.0, 0.15, 0.3)
        R = _decode(MUS_REVEL)
        pose(R, 0.0, fr / 30.0, min(len(R) / SR, (N - fr) / 30.0 + 1.0), -5.0, 1.5, 2.5)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    cl = sorted(cles + [(fr - 2, -40.0), (fr, 0.0)])
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.5, cles=cl, credit=CREDIT)


# ------------------------------------------------------------------ la scène
def build(duree=200.0):
    D, S = kit.scene(duree, vue='r2:temple', lumiere='jour')
    F = film2.Film(D, 13)
    A = acteurs(D, F)
    E, X, F1, F2, MB = A['evan'], A['chronox'], A['fond1'], A['fond2'], A['membres']
    M = F.acteur('Le Maître', x=-150.0, face=-1, d=10.0, pose='neutre')
    G1 = kit.acteur(D, 'fond3', -500.0, 1, 95.0, 'neutre_profil')          # deux autres fondateurs (foule, ne parlent pas)
    G2 = kit.acteur(D, 'fond5', -310.0, 1, 105.0, 'neutre_garde_profil')
    Adm = kit.acteur(D, 'sans', 0.0, 1, 0.0, 'a_terre')                     # souvenir (#23)
    Adm.visible = False
    E.warp(-400.0, 0.0); E.d = 0.0; E.face = 1; E.pose('neutre_profil')
    F1.warp(-355.0, 0.0); F1.d = 25.0; F1.face = 1; F1.pose('neutre_profil')
    F2.warp(-450.0, 0.0); F2.d = 30.0; F2.face = 1; F2.pose('neutre_3_4_calme')
    X.visible = False; X.warp(70.0, 0.0); X.d = 300.0
    for m in MB: m.visible = False
    st = dict(auras={}, cles=None)

    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)
    def tache(g): return kit.maintenant(D, g)

    def marche(a, x1, anim='marche', vit=1.2, fps=None, fin=None):
        a.visible = True; a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        yield from D.move(a, x=x1, dur=max(2, int(abs(x1 - a.x) / vit)), e='lin')
        if fin: a.pose(fin)

    def gp(a, taille=None, tete=0.11, **kw):
        """gros plan cadré sur l'image AFFICHÉE (grand portrait d'Evan compris)"""
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = ((taille or 1.0) * gfx.H / hb) if hb > 1.45 * h else ((taille or 1.15) * gfx.H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / gfx.H, **kw)

    def tremble(a, n, amp=0.9):
        for _ in range(n):
            a.jit = amp
            yield 1

    def coupe_aura(a, fondu=8):
        for e in st['auras'].pop(a, []): D.stop_fx(e, fondu)

    def energie(dt):
        """l'énergie noire qui rampe dans la cour (fumée sombre à reflets violets, au ras du sol)"""
        return [garde(D.fx('r_ombre', 100000, 'under', x=xo, y=0.0, n=7, taille=16.0, etale=2.4, montee=0.2, alpha=0.75,
                           delay=k * dt)) for k, xo in enumerate((260.0, 140.0, 20.0, -90.0, 330.0))]

    def ambiance():
        k = 0
        while True:
            son('ambiance/vent/vent_parc_01', 0.30, dur=25.0, fi=2.0, fo=2.0)
            if k % 2 == 0: son('ambiance/matin/parc_oiseaux_01', 0.22, dur=24.0, fi=2.0, fo=3.0)
            k += 1
            yield 22 * 30

    def main():
        tache(ambiance())
        # ======================================================== #0 : la cour principale, le Maître devant les fondateurs
        kit.plan_large(D, -170.0, z=2.5, duree=150, pousse=1.05, label='#0 cour du temple')
        yield 84
        kit.plan_groupe(D, M, E, F1, F2, G1, G2, duree=130, label='#0 rassemblement')
        yield 46
        # #1–3
        M.look(E)
        yield from F.L(1, cadre='gros', pose='enseigne_main_levee', apres='neutre')
        yield from F.L(2, cadre='gros', pose='sur_de_lui_yeux_mi_clos', apres='neutre_profil')
        yield from F.L(3, cadre='gros', geste='poings_entrechoques', apres='poings_entrechoques_fixe')
        # #4 : Evan reste silencieux
        kit.gros_plan(D, E, duree=80, label='#4 Evan silencieux')
        yield 56
        # #5
        yield from F.L(5, cadre='gros', pose='mains_ouvertes', apres='neutre')
        # #6–7 : une interface apparaît
        kit.plan_groupe(D, E, F1, F2, G1, G2, duree=170, label='#6 interface')
        son('tech/notifications/ding_instrument_grave_01', 0.7)
        n7 = F.carte(7, style='role', pos='haut')
        yield 34
        # #8 : une aura entoure chaque participant
        for k, a in enumerate((E, F1, F2, G1, G2)):
            st['auras'][a] = aura(D, a)
            decor2.lumiere(D, a.x, 18.0, OR, 0.5, 60.0, 30)
            if k % 2 == 0: son('puissance/charge/aura_0%d' % (2 + k // 2), 0.45, at=a.x)
            yield 5
        F1.pose('surpris_bras_leves_de_face'); F2.pose('poings_entrechoques_fixe')
        yield max(20, n7 - 59)
        kit.gros_plan(D, E, taille=0.95, duree=60, label='#8 aura d\'Evan')
        E.pose('pret_poings')
        yield 44
        kit.plan_large(D, -230.0, z=4.2, duree=100, pousse=1.03, label='#8 calme avant')
        yield 34
        # ======================================================== #9 : la porte explose, énergie noire
        D.mark('m_explosion')
        D.flash(6, alpha=0.9); D.cam.shake(14, 34)
        decor2.pose(D, 'temple', lumiere='jour', etat='simulation')
        decor2.choc(D, 0.0, 60.0, 1.0, rayon=1600.0)
        D.fx('r_explosion', 60, 'over', x=0.0, y=90.0, r=95.0, force=1.0, sol=0.0, matiere='pierre', couleur=COUL['purple'], d=600.0)
        D.fx('r_debris', 60, 'over', x=0.0, y=60.0, n=26, force=7.0, matiere='pierre', sol=0.0, taille=4.0, d=560.0)
        son('puissance/explosions/explosion_enorme_02', 1.0); son('puissance/debris/eboulis_gravats_01', 0.6)
        son('puissance/grondements/grondement_sol_01', 0.5, dur=3.0, fo=1.0)
        for a in (E, F1, F2, G1, G2): a.jit = 2.0
        F1.pose('peur_cri_de_face'); F2.pose('colere_garde_face'); G1.pose('recule_effraye'); G2.pose('accroupi_pret_fixe')
        E.pose('surprise'); M.face = 1; M.pose('neutre')
        yield 30
        ombre = energie(9)
        son('tech/glitch/champ_electromagnetique_02', 0.40, dur=8.0, fi=1.0, fo=2.5)
        kit.plan_large(D, -100.0, z=3.4, duree=110, pousse=1.04, label='#9 porte détruite')
        yield 70
        # #10 : une silhouette familière sort de la fumée
        X.visible = True; X.face = 1; X.play('apparait', fps=8, loop='once')
        son('puissance/teleportation/magie_resonance_01', 0.5)
        yield 14
        X.play('marche_vers_camera', fps=7, loop='loop')

        def avance():
            for k in range(96):
                X.d = 300.0 * (1.0 - (k + 1) / 96.0); X.x = 70.0 + 160.0 * (k + 1) / 96.0
                yield 1
            X.d = 0.0; X.face = -1; X.pose('neutre')
        tache(avance())
        kit.plan_large(D, 150.0, z=4.4, duree=110, pousse=1.06, label='#10 Chronox apparaît')
        yield 60
        # #11
        E.look(X)
        yield from F.L(11, cadre='gros', geste='surprise_exclamation', apres='pret_poings')
        while X.d > 0.5: yield 1
        # #12 : les autres fondateurs reculent
        kit.plan_large(D, -430.0, z=4.0, duree=90, label='#12 ils reculent')
        for a, x1, an, fin in ((F1, -470.0, 'court', 'surpris_bras_leves_de_face'), (F2, -545.0, 'court', 'colere_garde_face'),
                               (G1, -610.0, 'court', 'recule_effraye'), (G2, -430.0, 'court', 'accroupi_pret_fixe')):
            tache(marche(a, x1, an, vit=3.4, fps=14, fin=fin))
        son('ambiance/pas/pas_rapides_beton_01', 0.5, dur=1.2, fo=0.4)
        yield 40
        for a in (F1, F2, G1, G2): a.face = 1
        yield 8
        yield from F.L(13, cadre='gros', pose='peur_cri_de_face', pos='cri')
        yield from F.L(14, cadre='gros', pose='parle_bouche_ouverte', pos='cri', apres='colere_garde_face')
        # #15 : le Maître s'avance
        kit.plan_a_deux(D, M, X, duree=120, label='#15 le Maître s\'avance')
        M.look(X)
        yield from marche(M, -70.0, 'marche', vit=1.1, fps=6, fin='neutre')
        yield 10
        # #16
        yield from F.L(16, cadre='gros', pose='tend_la_main', apres='tend_la_main')
        # #17 : Chronox apparaît devant lui ; rayon noir ; pluie de pixels
        kit.plan_a_deux(D, M, X, duree=80, label='#17 rayon noir')
        D.fx('r_teleport', 12, 'over', x=X.x, y=0.0, h=X.sh.stand_h, couleur=COUL['purple'], sens=1)
        son('puissance/teleportation/disparition_pop_02', 0.7); X.visible = False
        yield 4
        X.warp(M.x + 44.0, 0.0); X.look(M); X.visible = True; X.pose('tir_paume', 2)
        D.fx('r_teleport', 12, 'over', x=X.x, y=0.0, h=X.sh.stand_h, couleur=COUL['purple'], sens=-1)
        son('puissance/teleportation/apparition_claque_01', 0.8)
        M.pose('choc_de_face'); M.jit = 2.0
        kit.plan_a_deux(D, M, X, z=9.0, duree=60, pousse=1.06)
        yield 10
        X.pose('tir_paume', 3)
        lead = X.sh.lead_point(X.gk, X.faces, X.air)
        bx, by = X.x + X.face * (lead[0] + 2.0), X.y + lead[1]
        ray = garde(D.fx('r_faisceau', 26, 'over', x0=bx, y0=by, x1=M.x - 70.0, y1=by - 4.0, largeur=7.0, couleur='sombre',
                         sombre=True, pousse=3))
        son('tech/lasers/blaster_ressort_03', 0.9); son('puissance/explosions/explosion_moyenne_04', 0.6)
        son('tech/glitch/interference_hf_02', 0.6, dur=2.0, fo=0.6)
        decor2.lumiere(D, M.x, by, COUL['purple'], 0.9, 120.0, 24); D.cam.shake(6, 14)
        yield 6
        M.pose('choc_de_face')
        pixels(D, M, 80, [(0, 0.0), (8, 0.15), (56, 1.0)], sens=1.0, bloc=2, front=(200, 240, 255), teinte=(255, 160, 230))
        D.glitch(3, 0.6)
        yield 22
        D.stop_fx(ray, 6)
        X.pose('neutre')
        yield 34
        # #18 : UTILISATEUR SUPPRIMÉ.
        D.mark('m_supprime')
        F.info('', F.texte(18), style='alerte', pos='centre', dur=86)
        son('tech/bips/erreur_buzz_jeu_02', 0.6)
        kit.plan_groupe(D, E, F1, F2, G1, G2, duree=100, label='#18 supprimé')
        E.pose('choque_face')
        yield 86
        # ======================================================== #19 : panique
        kit.plan_large(D, -310.0, z=3.2, duree=150, pousse=1.04, label='#19 panique')
        son('ambiance/foule_reactions/foule_cris_01', 0.35, dur=5.0, fi=0.3, fo=1.5)
        G1.face = -1; G1.pose('trois_quarts_bras_tendu')                       # il tente d'ouvrir un portail…
        po = D.fx('r_onde', 40, 'over', x=G1.x - 26.0, y=22.0, r=24.0, r0=4.0, plat=1.0, force=0.6, couleur=COUL['cyan'], d=G1.d)
        son('puissance/teleportation/magie_scintille_03', 0.5)
        yield 18
        coupe_aura(G2, 4); G2.pose('tete_baissee_de_face')                     # … un autre désactive son rôle
        son('puissance/charge/descente_puissance_02', 0.5, at=G2.x)
        yield 12
        D.glitch(2, 0.5); son('tech/bips/erreur_instrument_01', 0.5)           # le portail échoue
        G1.pose('recule_effraye'); G1.face = 1
        yield 14
        coupe_aura(F2, 4); son('puissance/charge/descente_puissance_04', 0.4, at=F2.x)
        for a, x1, v in ((G1, -1500.0, 7.0), (G2, -1450.0, 7.0), (F1, -930.0, 6.0), (F2, -990.0, 6.0)):
            tache(marche(a, x1, 'court', vit=v, fps=15, fin=('surpris_bras_leves_de_face' if a is F1 else
                                                              ('colere_garde_face' if a is F2 else None))))
        # Chronox reparaît devant la porte en ruine
        D.fx('r_teleport', 12, 'over', x=X.x, y=0.0, h=X.sh.stand_h, couleur=COUL['purple'], sens=1); X.visible = False
        son('puissance/teleportation/disparition_pop_04', 0.5)
        yield 8
        X.warp(250.0, 0.0); X.face = -1; X.visible = True; X.pose('bras_croises')
        D.fx('r_teleport', 12, 'over', x=X.x, y=0.0, h=X.sh.stand_h, couleur=COUL['purple'], sens=-1)
        son('puissance/teleportation/apparition_claque_02', 0.5)
        E.pose('choque_face')
        yield 40
        kit.plan_large(D, -960.0, z=4.2, duree=60, label='#19 ils fuient')
        yield 36
        # #20–21
        F1.face = 1; F2.face = 1
        yield from F.L(20, cadre='gros', pose='s_exclame_trois_quarts', pos='cri', apres='surpris_bras_leves_de_face')
        yield from F.L(21, cadre='gros', pose='parle_bouche_ouverte', pos='cri', apres='colere_garde_face')
        for a in (G1, G2):
            coupe_aura(a, 2); a.visible = False
        # #22 : Chronox avance vers les bâtiments ; des membres fictifs se cachent derrière les murs
        X.play('marche_lente', fps=6, loop='loop'); X.face = -1

        def chronox_avance():
            while X.x > 80.0:
                X.x = max(80.0, X.x - 0.6)
                yield 1
            X.pose('neutre')
        tache(chronox_avance())
        for m, x0, x1, d in zip(MB, (-380.0, -330.0), (-730.0, -676.0), (300.0, 286.0)):   # derrière la lanterne de pierre
            m.warp(x0, 0.0); m.d = d; m.visible = True
            tache(marche(m, x1, 'court', vit=3.2, fps=14, fin=('accroupi' if m.char == 'fond4' else 'se_protege_peur')))
        kit.plan_large(D, -640.0, z=6.0, duree=140, pousse=1.04, label='#22 membres cachés')
        yield 120
        kit.gros_plan(D, X, taille=0.75, duree=90, label='#22 il avance')
        yield 50
        # #23 : Evan tremble ; flash (2 s) : Snowdin et l'administrateur
        E.look(X); E.pose('portrait_serieux')
        gp(E, taille=0.8, tete=0.16, duree=90, label='#23 Evan tremble')
        tache(tremble(E, 54, 0.8))
        son('ambiance/coeur/battement_coeur_rapide_01', 0.6, dur=2.6, fo=0.6)
        yield 54
        D.mark('m_flash')
        for o in ombre: D.stop_fx(o, 0)
        caches = [a for a in D.actors if a.visible and a is not Adm]
        for a in caches: a.visible = False
        D.flash(4, alpha=0.95); D.glitch(3, 0.8)
        decor2.pose(D, 'snowdin', lumiere='neige', etat='ravage')
        D.bg = dict(D.bg); D.bg['dim'] = 0.2; D.bg['dim_color'] = (30, 18, 18)
        Adm.visible = True; Adm.warp(0.0, 0.0); Adm.face = 1; Adm.pose('a_terre')
        kit.plan_large(D, 10.0, z=7.5, pieds=0.78, duree=30, pousse=1.06, label='#23 souvenir : l\'administrateur')
        son('tech/glitch/interference_gsm_02', 0.55, dur=2.0, fo=0.5); son('ambiance/coeur/battement_coeur_unique_01', 0.9)
        yield 28
        D.flash(3, alpha=0.8)
        kit.plan_large(D, 10.0, z=12.0, pieds=0.72, duree=34, pousse=1.08)
        yield 6
        pixels(D, Adm, 40, [(0, 0.0), (26, 1.0)], sens=-1.0, bloc=2, front=(255, 255, 255), teinte=(255, 120, 120))
        son('ambiance/coeur/battement_coeur_unique_02', 0.9)
        yield 26
        D.flash(5, alpha=0.95)
        decor2.pose(D, 'temple', lumiere='jour', etat='simulation')
        for a in caches: a.visible = True
        Adm.visible = False
        ombre = energie(0)
        # #24 : il serre les poings
        E.pose('portrait_poing_serre')
        gp(E, taille=0.8, tete=0.16, duree=110, label='#24 il serre les poings')
        tache(tremble(E, 16, 0.5))
        son('voix/generique/essoufflement_homme_01', 0.3, dur=2.0, fo=0.6)
        yield 40
        # #25
        yield from F.L(25, pose='portrait_poing_serre')
        # #26 : il se place entre Chronox et les bâtiments
        while X.x > 80.5: yield 1
        X.face = -1; X.pose('neutre')
        E.pose('pret_poings')
        kit.plan_large(D, -150.0, z=3.6, duree=60, label='#26 il se place')
        yield 6
        E.play('sprint', fps=16, loop='loop')
        son('combat/whoosh/dash_rapide_01', 0.7)
        yield from D.move(E, x=-330.0, dur=8, e='out')
        E.play('derape', fps=14, loop='once'); son('combat/chutes/glissade_pierre_02', 0.5)
        D.fx('r_poussiere', 26, 'over', x=E.x + 8.0, y=0.0, n=6, taille=5.0, couleur='beton', dir=20.0, vitesse=1.6, alpha=0.5)
        yield 12
        E.face = 1; E.pose('pret_poings')
        for o in ombre: D.stop_fx(o, 30)
        yield 26
        # #27–33 : les fondateurs, derrière lui
        F1.face = 1; F2.face = 1
        yield from F.L(27, cadre='gros', pose='peur_cri_de_face', pos='cri', apres='surpris_bras_leves_de_face')
        E.face = -1; E.pose('pointe_du_doigt')
        yield from F.L(28, cadre='gros', pose='pointe_du_doigt', apres='pret_poings')
        yield from F.L(29, cadre='gros', pose='parle_bouche_ouverte', pos='cri', apres='neutre_garde_profil')
        E.face = -1; E.pose('portrait_colere_poings')
        gp(E, taille=0.8, tete=0.16, duree=80)
        yield from F.L(30, pose='portrait_colere_poings', pos='cri')
        # #31 : personne ne bouge
        E.pose('pret_poings')
        kit.plan_groupe(D, F1, F2, duree=70, label='#31 personne ne bouge')
        F1.pose('surpris_bras_leves_de_face'); F2.pose('neutre_garde_profil')
        yield 56
        # #32 : Evan se retourne vers Chronox
        kit.gros_plan(D, E, duree=60, label='#32 il se retourne')
        yield 12
        E.face = 1; E.pose('neutre_profil')
        yield 22
        # #33
        yield from F.L(33, cadre='gros', pose='neutre_profil', apres='pret_poings')
        # ======================================================== #34–44 : COMBAT (séquence de l'équipe combat)
        for a in list(st['auras']): coupe_aura(a, 6)
        F1.warp(-930.0, 0.0); F1.d = 40.0; F1.face = 1; F1.pose('surpris_bras_leves_de_face')
        F2.warp(-990.0, 0.0); F2.d = 90.0; F2.face = 1; F2.pose('neutre_garde_profil')
        X.warp(80.0, 0.0); X.d = 0.0; X.face = -1; X.pose('neutre'); X.visible = True
        E.warp(-330.0, 0.0); E.face = 1; E.pose('pret_poings')
        for m, x, d, po in zip(MB, (-650.0, -590.0), (470.0, 490.0), ('accroupi', 'se_protege_peur')):
            m.warp(x, 0.0); m.d = d; m.face = 1; m.pose(po)
        D.mark('m_face')
        kit.plan_a_deux(D, E, X)                                        # face à face (entrée du combat)
        yield 14
        D.mark('m_combat')
        yield from combat(D, S, F, A)
        # ======================================================== #45 : écran blanc
        D.mark('m_blanc')
        blanc = garde(D.fx('flash', 100000, 'screen', color=BLANC, alpha=1.0, curve='hold'))
        s = 1 if X.x >= E.x else -1                                     # côté de Chronox
        ex = E.x
        decor2.pose(D, 'temple', lumiere='jour', etat='simulation', garde=True)
        for a in (F1, F2, *MB): a.visible = False
        X.warp(ex + s * 215.0, 0.0); X.look(E); X.pose('tir_paume', 2); X.visible = True
        M.warp(ex + s * 74.0, 0.0); M.d = 0.0; M.face = -s; M.pose('neutre'); M.visible = False
        E.face = s; E.pose('charge_bras_ecartes', 2); E.jit = 0.0
        kit.gros_plan(D, E, taille=0.95, duree=150, pousse=1.03, label='#45 écran blanc')
        yield 46
        # #46 : Evan ouvre les yeux ; le décor entier se reconstitue ; Chronox disparaît ; le Maître, intact
        D.mark('m_revel')
        D.stop_fx(blanc, 0)
        rec = garde(D.fx('s13_blocs', 60, 'screen', prog=[(0, 0.0), (52, 1.0)], couleur=BLANC, lisere=(255, 225, 140)))
        son('tech/scan/scanner_lent_01', 0.45, dur=3.0, fo=0.8); son('puissance/teleportation/magie_scintille_05', 0.5)
        yield 40
        E.pose('surprise')
        yield 20
        kit.plan_large(D, ex + s * 110.0, z=4.5, duree=200, pousse=1.04, label='#46 la cour se reconstitue')

        def recompose(n):
            for k in range(1, n + 1):
                D.bg = dict(D.bg); D.bg['mix'] = (NORMAL, k / n)
                if k == n // 2: decor2.repare(D)
                if k % 12 == 0: D.glitch(1, 0.3)
                yield 1
            decor2.pose(D, 'temple', lumiere='jour', etat='normal', garde=False)
        tache(recompose(80))
        son('tech/glitch/modem_connexion_01', 0.25, dur=2.6, fi=0.2, fo=0.8)
        yield 12
        pixels(D, X, 70, [(0, 0.0), (50, 1.0)], sens=-1.0, bloc=2, front=(255, 220, 255), teinte=(150, 210, 255))
        son('puissance/teleportation/teleport_envol_01', 0.6)
        yield 30
        mp = pixels(D, M, 62, [(0, 1.0), (50, 0.0)], sens=-1.0, bloc=2, front=(255, 245, 210), teinte=(150, 230, 255))
        son('puissance/teleportation/magie_resonance_02', 0.6)
        yield 50
        M.visible = True; D.stop_fx(mp, 0)
        yield 34
        kit.plan_a_deux(D, E, M, duree=110, label='#46 le Maître, intact')
        E.pose('choque_face')
        yield 40
        # #47–48
        E.look(M)
        yield from F.L(47, cadre='gros', pose='surprise', apres='neutre_profil')
        yield from F.L(48, cadre='gros', pose='yeux_fermes_serein', apres='neutre')
        # #49 : les autres fondateurs réapparaissent dans la cour
        F1.warp(ex + s * 160.0, 0.0); F1.d = 20.0; F1.face = -s; F1.pose('surpris_bras_leves_de_face')
        F2.warp(ex + s * 215.0, 0.0); F2.d = 30.0; F2.face = -s; F2.pose('neutre_3_4_calme')
        G1.warp(ex + s * 250.0, 0.0); G1.d = 70.0; G1.face = -s; G1.pose('neutre_profil')
        G2.warp(ex + s * 190.0, 0.0); G2.d = 95.0; G2.face = -s; G2.pose('neutre_garde_profil')
        kit.plan_large(D, ex + s * 140.0, z=4.6, duree=120, label='#49 ils réapparaissent')
        for k, a in enumerate((F1, F2, G1, G2)):
            e = pixels(D, a, 40, [(0, 1.0), (34, 0.0)], sens=-1.0, bloc=2, front=(255, 245, 210), teinte=(150, 230, 255))

            def revient(a=a, e=e):
                yield 34
                a.visible = True; D.stop_fx(e, 0)
            tache(revient())
            son('puissance/teleportation/magie_scintille_0%d' % (1 + k), 0.4)
            yield 9
        yield 60
        # #50–55
        yield from F.L(50, cadre='gros', pose='s_exclame_trois_quarts', apres='surpris_bras_leves_de_face')
        M.face = s
        yield from F.L(51, cadre='gros', pose='neutre')
        yield from F.L(52, cadre='gros', pose='main_a_la_joue_dubitatif', apres='neutre_3_4_calme')
        yield from F.L(53, cadre='gros', pose='neutre', pause=6)
        # #54 : le Maître désigne Evan
        kit.plan_a_deux(D, E, M, duree=90, label='#54 il désigne Evan')
        M.face = -s; M.pose('pointe_du_doigt')
        yield 30
        yield from F.L(55, cadre='gros', pose='pointe_du_doigt', apres='neutre')
        yield from F.L(56, cadre='gros', pose='main_sur_la_tete', apres='neutre_profil')
        yield from F.L(57, cadre='gros', pose='yeux_fermes_serein', apres='neutre')
        # #58 : silence
        kit.plan_groupe(D, E, M, F1, F2, duree=110, label='#58 silence')
        yield 60
        # #59 : la longue réplique ; on regarde ceux qui l'écoutent
        n59 = F.bg(59, pose='enseigne_main_levee', apres='neutre')
        kit.gros_plan(D, M, duree=n59 // 3 + 20)
        yield n59 // 3
        F1.pose('regarde_en_bas'); F2.pose('tete_baissee_triste')
        kit.plan_groupe(D, F1, F2, G1, G2, duree=n59 // 3 + 20, label='#59 ils baissent les yeux')
        yield n59 // 3
        E.pose('neutre_profil')
        kit.champ(D, M, E, duree=n59 - 2 * (n59 // 3) + 30)
        yield n59 - 2 * (n59 // 3)
        # #60 : Fondateur 1 proteste
        yield from F.L(60, cadre='gros', pose='proteste_bouche_ouverte', apres='proteste_bouche_ouverte')
        # #61 : le Maître tourne lentement la tête
        M.face = -s; M.play('demi_tour_par_la_face', fps=4, loop='once')   # anim dessinée vers la GAUCHE : de lui vers Fondateur 1
        kit.gros_plan(D, M, duree=80, label='#61 il tourne la tête')
        yield 48
        M.face = s; M.pose('neutre')
        yield 10
        yield from F.L(62, cadre='gros', pose='neutre')
        # #63 : le fondateur baisse les yeux
        F1.pose('regarde_en_bas')
        kit.gros_plan(D, F1, duree=70, label='#63 il baisse les yeux')
        yield 50
        yield from F.L(64, cadre='gros', pose='yeux_fermes_serein', apres='neutre')
        # #65 : il tend la main vers Evan
        M.face = -s; M.pose('tend_la_main')
        kit.plan_a_deux(D, E, M, duree=120, label='#65 main tendue')
        son('ambiance/vent/vent_parc_01', 0.2, dur=4.0, fi=0.5, fo=1.5)
        yield 40
        yield from F.L(66, cadre='gros', pose='tend_la_main')
        E.pose('neutre_profil')
        kit.champ(D, E, M, duree=110)
        yield 70
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    st['cles'] = sorted(A['cles'])
    if all(k in D.marks for k in ('m_explosion', 'm_face', 'm_blanc', 'm_revel')): musique_s13(D, st['cles'])
    return D


def build_juste():
    D = build(260.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s13 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 40) / 30.0)
    print('  [s13] repères :', {k: v for k, v in D.marks.items() if k.startswith('m_') or k in ('fin',) or k.startswith('s13_')})
    return D


if __name__ == '__main__':
    film2.run(build_juste, 's13', workers=2, fondu=(6, 36))
