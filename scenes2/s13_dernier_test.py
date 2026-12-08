"""s13 « Le dernier test » — COMBAT 3 seulement (battements #34–44) : Evan contre une SIMULATION de Chronox (base), au temple.
Chronox domine complètement (il pare d'une paume, ne recule presque pas) ; Evan perd mais se bat avec courage : il varie ses
attaques, lit les coups, renvoie vers le ciel une sphère noire tirée sur les bâtiments où se cachent les membres, attire Chronox
au bout de la cour vide d'un coup de pied, puis encaisse deux chutes de plus en plus dures ; à la fin il écarte les bras devant
ceux qui sont derrière lui et prend le rayon noir. Le reste de la scène (dialogue #0–33, #45–66) est fait par l'équipe suivante,
qui appelle `combat(D, S, F, A)` entre ses séquences.

  python3 -I scenes2/s13_dernier_test.py [build | png [images…]]      -> out/film2/s13.mp4

Pour l'équipe dialogue : avant `yield from combat(D, S, F, A)`, le décor posé est `temple` état `simulation` (lumière `jour`) ;
A = acteurs(D, F) (Evan entre Chronox et les bâtiments, Fondateurs 1 et 2 en retrait à gauche, deux membres fictifs accroupis
près du mur d'enceinte ; le Maître n'y est pas : il a été « supprimé » au #17). Musique : MUSIQUE à partir de #34 (debut_s 0,7) ;
`A['cles']` reçoit ses clés (image, dB relatifs) pour les répliques. À la sortie : flash BLANC plein écran qui monte puis tient
(il enchaîne sur #45 « Écran blanc »), rayon / aura / sphère arrêtés, caméra rendue à la scène, Evan debout bras écartés.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2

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


def build(duree=60.0):
    D, S = kit.scene(duree, vue='r2:temple:simulation', lumiere='jour')
    F = film2.Film(D, 13)
    A = acteurs(D, F)

    def main():
        for k in range(int(D.N / 660) + 1):
            kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.3, f=k * 660, dur=25.0, fi=2.0, fo=2.0)
        kit.plan_a_deux(D, A['evan'], A['chronox'])              # fin de #33 : face à face (hors plage, juste pour l'entrée)
        yield 14
        yield from combat(D, S, F, A)
        F.fin(sauf=[b['i'] for b in F.b if b['i'] not in PLAGE])
        D.mark('fin')
        yield D.N

    kit.musique(D, MUSIQUE, debut_s=0.7, db=-3.0, fondu_in=0.15, fondu_out=0.3)
    D.run(main())
    D.kit['musique']['cles'] = sorted(A['cles'])
    return D


def build_juste():
    D = build(60.0)
    fin = D.marks.get('fin')
    return D if fin is None else build((fin + 2) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's13', workers=2, fondu=(6, 0))
