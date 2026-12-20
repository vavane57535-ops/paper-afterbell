"""Scène 29 — GO ERZO ! Erzo contre Tango (déguisé en Evan, puis lui-même) sur « The Reason Gods Can Die ».
Combat calé sur la musique (carte : assets/music/film3/reason_gods_can_die.sections.json) ; moteur : engine/combat3.py.
  python3 -I scenes3/s29_go_erzo.py build | png f1 f2 … | (rien : rendu complet)"""
import os, sys, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film3, combat3, decor2, paths, sprites, pantin
from engine.director import FPS

MP3 = 'assets/music/film3/reason_gods_can_die.mp3'
F0 = 285                 # image où la musique démarre (9,5 s : le face-à-face et les cris du poste de sécurité)
COUPE = 185.80           # la musique s'arrête net ici (fin du 2e refrain) : Erzo écrasé contre le béton
FIN = 6.4                # silence après la coupe (s)
DUREE = F0 / FPS + COUPE + FIN
CHX, CHD = 124.0, 512.0  # Chann, à terre au pied des marches de l'école (les débris de la façade tomberont sur elle)
MUR = (-92.0, 112.0)     # là où le faux Evan s'écrase dans la façade (x, y) ; les bancs sont sur sa trajectoire
X0V = -43.0              # d'où il part (x), à peu près : les bancs sont posés sur la ligne X0V -> MUR


def musique_coupee(n_images):
    """le morceau précédé de F0 images de silence et COUPÉ NET à COUPE secondes (kit.musique ne sait pas faire ça seul)"""
    d = os.path.join(paths.ROOT, 'work', 's29f3'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'reason_s29_f%d_c%d_n%d.wav' % (F0, int(COUPE * 100), n_images))
    if not os.path.exists(p):
        af = 'atrim=0:%.3f,afade=t=out:st=%.3f:d=0.035,adelay=%d:all=1,apad' % (COUPE, COUPE - 0.035, round(F0 / FPS * 1000))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(paths.ROOT, MP3), '-af', af,
                        '-t', '%.2f' % (n_images / FPS + 1.0), '-ar', '48000', '-ac', '2', p], check=True)
    return p


def build(duree=DUREE):
    pantin.rig('erzo'); pantin.rig('tango')
    D, S = kit.scene(duree, vue='r2:cour:siege', lumiere='jour')
    F = film3.Film(D, 29)
    E = F.acteur('Erzo', x=-56, face=1)
    X = F.acteur('Evan', x=56, face=-1)                       # Tango sous les traits d'Evan (yeux rouges), puis lui-même
    X.skin = 'faux_evan'
    Ch = F.acteur('Chann', x=CHX, d=CHD, face=-1, pose='a_terre')
    As = F.acteur('Ashura', x=-352, d=176, face=1, pose='blesse_debout')
    E.sh.add_anim('releve_erzo', ['r14_6', 'r11_23', 'r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=12)
    E.sh.add_anim('ecrase_au_sol', ['r7_20'], fps=1)
    X.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    st = dict(mus=[(0, 0.0)], log=[], resp=0)

    REG_T = dict(coups_sol=['p_direct', 'p_ventre', 'p_circulaire', 'p_chasse', 'p_genou', 'p_coude', 'p_direct_ar'],
                 coups_air=['p_talon', 'p_direct', 'p_genou'], lanceur='p_uppercut', smash='p_ecrase', scheme='green', vitesse=23.0,
                 garde='p_garde', touche=('touche', 0), projete='projete', a_terre=('a_terre', 0), se_releve='se_releve',
                 course='p_course', saut='p_vol_poing', chute='projete', atterrit=('s_accroupit', 1), derape=('derape', 0))

    def main():
        C = combat3.Combat3(D, S, E, X, bornes=(-540, 540))
        C.regle(E, coups_sol=['p_direct', 'p_crochet', 'p_coude', 'p_genou', 'p_chasse', 'p_epaule', 'p_coup_de_tete'],
                coups_air=['p_coude', 'p_direct', 'p_marteau'], lanceur='p_uppercut', smash='p_marteau', scheme='fire', vitesse=18.0,
                garde='p_garde', touche=('touche', 0), projete='touche', a_terre=('tombe_assis_sonne', 4), se_releve='releve_erzo',
                course='sprint', saut='bond_poing_leve', chute='chute', atterrit='atterrit', derape=('derape', 2),
                essouffle='assis_epuise')
        C.regle(X, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort', 'coup_de_pied_haut'],
                coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], lanceur='uppercut_pied_montant', smash='coup_en_pique',
                scheme='blue', vitesse=22.0, garde=('garde_bloque', 2), touche=('touche_leger', 1), projete=('touche_lourd_assis', 1),
                a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court', course='sprint', saut='saute',
                chute='tombe_bras_ecartes', atterrit='atterrit', derape=('derape', 3), charge='charge_poings_serres',
                essouffle=('epuise_a_genoux', 2))
        R = C.real
        MARCHE = {E: 'marche_garde_3_4', X: 'idle_poings_balance'}

        # ------------------------------------------------------------------------------------------ petits outils
        def T(m): return F0 + int(round(m * FPS))

        def reste(m): return T(m) - D.f

        def jq(m, av=0):
            yield from C.jusqua(T(m) - int(av))

        def pre(A, mv, vite=1.0):
            m = S.move_def(A, mv)
            return max(1, int(round(m['contact'] * FPS / (m['fps'] * vite))))

        def a_temps(m, A, V, mv, **kw):
            """le coup TOUCHE à l'instant m de la musique (A déjà à portée : pas de course d'approche)"""
            k = pre(A, mv, kw.get('vite', 1.0))
            yield from jq(m, k)
            st['log'].append(('@ %s' % mv, m, round((D.f + k - F0) / FPS, 2)))
            yield from C.frappe(A, V, mv, glisse=9999.0, **kw)

        def mus(db, rampe=10):
            f0 = max(D.f, st['mus'][-1][0] + 1)
            st['mus'] += [(f0, st['mus'][-1][1]), (f0 + rampe, db)]

        def garde(*a):
            for p in a:
                C._libere(p); p.rot = 0.0; p.jit = 0.0
                if p.y <= C.sol + 1: p.air = False
                C._pose(p, 'guard')

        def face(a, b):
            a.look(b); b.look(a)

        def fige(A, mv):
            """A reste sur l'image de contact de son coup (bras ou jambe tenu par l'autre)"""
            A.pose(mv, S.move_def(A, mv)['contact'])

        def ecarte(A, V, dist=64.0, dur=8):
            """A se replace à `dist` de V en dérapant (les deux libres, au sol)"""
            yield from C.attendre(A, V)
            s = 1 if A.x >= V.x else -1
            dx = (V.x + s * dist) - A.x
            if abs(dx) > 6:
                C._pose(A, 'skid'); A.look(V)
                yield from C.glisse(A, dx=dx, dd=V.d - A.d, dur=dur, poussiere=True)
            garde(A); face(A, V)

        def replace(xe, xx, dur=12):
            """les deux regagnent en courant des positions données (remet le combat au milieu de la cour, sur le plan 0)"""
            yield from C.attendre(E, X)
            ts = []
            for a, x in ((E, xe), (X, xx)):
                C._libere(a); a.air = False; a.y = C.sol; a.rot = 0.0
                if abs(x - a.x) > 8 or abs(a.d) > 2:
                    if abs(x - a.x) > 8: a.face = 1 if x > a.x else -1
                    C._joue(a, 'run', fps=24, loop='loop', air=False)
                    C.son('dash', 0.4, at=a)
                    ts.append(D.go(C.glisse(a, dx=x - a.x, dd=-a.d, dur=dur, courbe='io', poussiere=True)))
            for t in ts: yield from D.join(t)
            C.prof = 0.0
            garde(E, X); face(E, X)

        def remplis(m, phrases, marge=14):
            """joue, dans l'ordre, les phrases (durée prévue en images, fonction) qui tiennent avant l'instant m de la musique"""
            for (n, fn) in phrases:
                if n > reste(m) - marge:
                    st['log'].append(('-- sautée : %s' % fn.__name__, reste(m), n)); continue
                f0 = D.f
                yield from fn()
                yield from C.attendre(E, X)
                st['log'].append((fn.__name__, D.f - f0, n))
                if D.f - f0 > n: print('  !! %s a duré %d images (prévu %d)' % (fn.__name__, D.f - f0, n))

        def nomme(ordre):
            for k, (n, fn) in enumerate(ordre):
                if fn.__name__ == '<lambda>': fn.__name__ = 'respire_%d' % k
            return ordre

        def releve_garde(V, A, plan=True, sol=0):
            """V se relève et AJUSTE SA GARDE (plan serré en contre-plongée). sol = images passées à terre avant (réaction
            lancée avec releve=False) : on le voit encaisser, l'autre attend."""
            yield from C.attendre(V)
            V.look(A)
            if sol:
                C.plan('PR', V, cadre='corps', hc=22.0, pousse=0.04, note='à terre')
                if A.y > C.sol + 1: yield from C.retombe(A)
                garde(A); A.look(V)
                yield int(sol)
                yield from C.releve(V)
            if plan: C.plan('PR', V, hc=9.0, dx=-0.10 * V.face, dur=22, note='il ajuste sa garde')
            V.pose('garde_profil_b') if V is E else C._pose(V, 'guard')
            yield 11
            C._pose(V, 'guard')
            yield 11

        def poussiere(x, f=0.6, d=None, sens=0):
            C.effet('poussiere', x, C.sol, f, sens=sens, **({} if d is None else dict(d=d)))

        def respire(m=None, n=40):
            """FACE-À-FACE entre deux échanges (jamais deux fois le même) ; m = jusqu'à cet instant de la musique"""
            yield from C.attendre(E, X)
            if m is not None: n = reste(m)
            if n < 8:
                if n > 0: yield n
                return
            garde(E, X); face(E, X)
            k = st['resp']; st['resp'] += 1
            f1 = D.f + n
            tango = X.char == 'tango'
            v = k % 5
            if v == 0 or n < 26:                                 # ils se tournent autour
                C.plan('PM', E, X, hc=14.0, pousse=0.05, note='face-à-face')
                yield from C.cercle(E, X, dur=n, angle=44.0, marche=None if tango else MARCHE)
            elif v == 1:                                         # le sourire de l'un, la garde de l'autre
                C.plan('GP' if not tango else 27.0, X, cadre='tete', dx=0.06 * X.face, pousse=0.05, note='il s\'amuse')
                X.pose('sourire_carnassier' if tango else 'rire_narquois')
                yield min(n, 22)
                if D.f < f1:
                    C.plan('PR', E, hc=9.0, dx=-0.10 * E.face, pousse=0.04, note='Erzo ne lâche pas')
                    E.pose('colere_garde_face')
                    yield f1 - D.f
            elif v == 2:                                         # Ashura regarde, de loin
                C.plan('PR', As, dx=-0.08, pousse=0.04, note='Ashura regarde')
                yield min(n, 24)
                if D.f < f1:
                    C.plan('PM', E, X, hc=12.0, note='face-à-face')
                    yield from C.cercle(E, X, dur=f1 - D.f, angle=36.0, marche=None if tango else MARCHE)
            elif v == 3:                                         # Erzo avance, en garde
                C.plan('PR', E, X, cadre='corps', hc=10.0, roll=-2.0, pousse=0.05, note='Erzo avance')
                E.play('colere_avance_en_garde', fps=max(5.0, 8 * 30.0 / n), loop='once')
                if not tango: X.play('idle_tape_du_pied', fps=7, loop='loop')
                s = 1 if X.x > E.x else -1
                yield from C.glisse(E, dx=s * max(0.0, min(18.0, abs(X.x - E.x) - 46.0)), dur=n, courbe='lin')
            else:                                                # les pieds, la poussière
                C.plan('GP', ((E.x + X.x) / 2, 5.0, 0.0), cadre='corps', pousse=0.04, note='leurs appuis')
                poussiere(E.x, 0.3); poussiere(X.x, 0.3)
                yield min(n, 14)
                if D.f < f1:
                    C.plan('PM', E, X, hc=30.0, note='face-à-face, plongée')
                    yield from C.cercle(E, X, dur=f1 - D.f, angle=40.0, marche=None if tango else MARCHE)
            garde(E, X); face(E, X)
            C.auto()

        # =========================================================================================== 0. face à face
        garde(E, X); face(E, X)
        B = [C.banc(X0V + (MUR[0] - X0V) * d / 545.0, d) for d in (120.0, 240.0, 360.0)]
        C.plan('PD', E, X, coupe=True, pousse=0.03, w=3.0, note='la cour : Erzo face au faux Evan')
        F.info('TERMINUS · POSTE DE SÉCURITÉ', 'CAM 04 — COUR DE FPE', pos='hg', dur=200)
        yield 22
        yield F.bg(1, pos='haut') + 2                                   # Darky : « Oh, il va le défoncer. »
        C.plan('PR', X, dx=0.12, pousse=0.05, note='le faux Evan')
        X.pose('pret_poings')
        yield from F.L(2, pause=2, pos='haut')                          # Sasaki : « Attends, c'est Tango, là ? »
        C.plan('TGP', X, cadre='tete', pousse=0.04, note='ses yeux rouges')
        yield from F.L(3, pause=2, pos='bas')                           # Darky : « Ouais ! Regarde ses yeux ! »
        C.plan('PR', E, hc=9.0, dx=-0.12, pousse=0.04, note='Erzo, contre-plongée')
        E.pose('colere_garde_face')
        yield F.bg(5, pos='cri') - 6                                    # Darky : « GO ERZO ! »
        C.plan('PM', E, X, note='les deux')
        garde(E, X)
        F.bg(6, pos='cri')                                              # Sasaki : « GO, GO ! » (sur les premiers chants)
        yield from C.jusqua(F0)
        D.mark('musique')

        # =========================================================================================== 1. intro (0 – 10 s)
        C.auto()
        yield from jq(0.7)
        yield from C._fonce(X, E, marge=40.0)                           # 9 : il fonce
        yield from C.esquive(E, X, 'coup_de_poing', dist=12.0)          # Erzo évite le premier coup…
        yield from C.redirige(E, X, 'coup_de_poing_fort', pw=3)         # … et lui renvoie le deuxième en pleine figure
        yield from C.attendre(X)
        X.look(E)                                                       # 10 : il regarde son poing
        C.plan('GP', X, dx=0.08 * X.face, pousse=0.06, note='il regarde son poing')
        X.play('souffle_sur_doigts', fps=9, loop='once')
        yield from jq(6.4)
        C.plan('GP', E, dx=-0.08 * E.face, note='Erzo')
        mus(-4.0)
        yield from F.L(11, acteur=E, geste='poings_entrechoques', pos='bas', pause=2)      # « Allez, viens ! »
        mus(0.0)
        garde(E, X); face(E, X)
        C.auto()
        yield from jq(10.0, 4)

        # =========================================================================================== 2. couplet 1 (10 – 64 s)
        # 12 : Tango multiplie les attaques, trop vite ; Erzo est projeté, se relève, ajuste sa garde… et lit de mieux en mieux
        def a_eclair():                                                  # il disparaît, trois coups, Erzo vole
            yield from C.teleport(X, devant=E)
            yield from C.combo(X, E, ['coup_de_poing', 'coup_de_poing_2', 'coup_de_pied_haut'], pw=1, pw_fin=3,
                               fin=dict(kind='envol', releve=False))
            yield from releve_garde(E, X, sol=12)

        def a_traverse():                                                # il le traverse en flèche, puis revient dans son dos
            yield from ecarte(X, E, 84.0, dur=6)
            yield from C.frappe(X, E, 'dash_flamme', pw=2, reaction=dict(kind='recul', dist=10, dur=5), recup=1, glisse=9999.0)
            yield from C.tourne(X, E, dur=7, rayon=30.0)
            yield from C.frappe(X, E, 'coup_de_pied_arriere', pw=3, reaction='sol')
            yield from C.recule(X, 40.0)
            X.play('idle_tape_du_pied', fps=7, loop='loop')
            yield from releve_garde(E, X)

        def a_balayette():                                               # fauché, cueilli en l'air
            yield from ecarte(X, E, 70.0, dur=6)
            yield from C.frappe(X, E, 'balayette_glissee', pw=2, reaction=dict(kind='haut', hauteur=30.0, montee=6, flotte=14), recup=1,
                                glisse=9999.0)
            yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, reaction=dict(kind='envol', vx=15.0), recup=3)
            yield from C.retombe(X)
            yield from releve_garde(E, X, plan=False)

        def a_erzo_charge():                                             # Erzo charge : son grand direct ne trouve que du vent
            yield from ecarte(X, E, 110.0, dur=8)
            C.plan('PM', E, cadre='corps', w=10.0, hc=10.0, note='Erzo charge')
            yield from C._fonce(E, X, marge=46.0)
            C.auto(coupe=False)
            yield from C.esquive(X, E, 'grand_direct', sens='dos')
            yield from C.frappe(X, E, 'coup_de_pied', pw=3, reaction=dict(kind='recul', dist=44, dur=12, poussiere=True))
            yield from C.attendre(E)
            E.look(X); C._pose(E, 'skid')
            yield 6
            garde(E)

        def a_pluie():                                                   # une pluie de coups sur sa garde, puis le gros
            yield from C.frappe(X, E, 'rafale_de_poings', pw=1, res='block', recup=1, pousse=6.0)
            yield from C.frappe(X, E, 'coup_de_poing_2', pw=1, res='block', recup=1, pousse=6.0, vite=1.2)
            yield from C.frappe(X, E, 'coup_de_pied', pw=1, res='block', recup=1, pousse=6.0, vite=1.2)
            yield from C.frappe(X, E, 'coup_de_poing_fort', pw=4, reaction=dict(kind='envol', vx=20.0, releve=False))
            yield from releve_garde(E, X, sol=14)

        def a_dessus():                                                  # il tombe du ciel : Erzo pare au-dessus de sa tête, le sol craque
            yield from ecarte(X, E, 62.0, dur=6)
            yield from C.saut(X, x=E.x + (26.0 if X.x > E.x else -26.0), y=64.0, h=22.0, dur=10, atterrit=False)
            C.plan('PR', E, X, cadre='corps', hc=6.0, roll=3.0, note='il tombe du ciel')
            yield from C.frappe(X, E, 'pietinement_pique', pw=4, res='block', recup=1, pousse=0.0, glisse=9999.0)
            C._crash(E.x, 0.7); E.pose('p_absorbe')
            yield 5
            yield from C.saut(X, x=X.x + (58.0 if X.x > E.x else -58.0), h=26.0, dur=11)       # il rebondit sur sa garde
            garde(E, X); face(E, X)
            C.auto()

        def a_lanceur():                                                 # envoyé en l'air, martelé, écrasé
            yield from C.lanceur(X, E, 'uppercut_pied_montant', pw=3, hauteur=84.0)
            yield from C.combo_aerien(X, E, ['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], pw=1)
            yield from C.smash(X, E, 'coup_en_pique', pw=4, ralenti=None, releve=False)
            yield from releve_garde(E, X, sol=16)

        def a_profondeur():                                              # il lui tourne autour : Erzo le cherche des yeux
            C.plan('PM', E, cadre='corps', hc=40.0, note='il lui tourne autour')
            E.pose('colere_garde_face')
            yield from C.tourne(X, E, dur=8, rayon=44.0)
            E.look(X)
            yield from C.tourne(X, E, dur=7, rayon=44.0, devant=True)
            yield from C.tourne(X, E, dur=7, rayon=40.0)
            C.auto(coupe=False)
            yield from C.frappe(X, E, 'crochet_trainee', pw=3, reaction=dict(kind='recul', dist=40, dur=11, poussiere=True))
            yield from C.attendre(E)
            garde(E); face(E, X)

        def a_trois_esquives():                                          # trois coups d'Erzo, trois esquives, la riposte
            yield from ecarte(X, E, 56.0, dur=6)
            yield from C.esquive(X, E, 'p_direct', sens='arriere', dist=26.0)
            t = D.go(C.pas_de_cote(X, dd=24.0, dur=4, retour=6, attente=4))
            yield from C.frappe(E, X, 'p_crochet', pw=2, res='whiff', recup=1, glisse=9999.0)
            yield from D.join(t)
            yield from C.esquive(X, E, 'grand_direct', sens='dos')
            yield from C.frappe(X, E, 'coup_de_poing_fort', pw=3, reaction=dict(kind='envol', vx=16.0, releve=False))
            yield from releve_garde(E, X, sol=12)

        def a_saisie_ratee():                                            # Erzo veut l'attraper : il n'est déjà plus là
            yield from ecarte(X, E, 52.0, dur=6)
            t = D.go(C.geste(E, 'p_saisit'))
            yield 4
            yield from C.teleport(X, au_dessus=E, ecart=58.0)
            yield from D.join(t)
            yield from C.frappe(X, E, 'coup_en_pique', pw=3, reaction='sol', recup=2, glisse=9999.0)
            yield from C.saut(X, x=X.x + (50.0 if X.x > E.x else -50.0), h=18.0, dur=9)
            yield from releve_garde(E, X, plan=False)

        def a_bloque_tout():                                             # cette fois il pare tout
            for k, mv in enumerate(('coup_de_poing', 'coup_de_pied', 'crochet_trainee', 'coup_de_poing_2')):
                yield from C.frappe(X, E, mv, pw=1, res='block', recup=1, pousse=7.0, vite=1.25)
            yield from C.frappe(X, E, 'coup_de_poing_fort', pw=4, res='block', pousse=44.0)
            yield from C.attendre(E)
            C.plan('GP', E, dur=18, dx=-0.08 * E.face, note='il a tout bloqué')
            yield 18

        def a_feinte():                                                  # il veut dévier… le coup vient de derrière
            yield from ecarte(X, E, 60.0, dur=6)
            t = D.go(C.geste(E, 'p_devie'))
            yield from C.teleport(X, derriere=E)
            yield from C.frappe(X, E, 'coup_de_pied', pw=3, reaction=dict(kind='recul', dist=46, dur=12, poussiere=True))
            yield from D.join(t)
            yield from releve_garde(E, X, plan=False)

        def a_echange():                                                 # premier vrai échange : Erzo tient
            yield from C.rafale(E, X, dur=40, coupsA=['p_direct', 'p_coude', 'p_crochet'],
                                coupsB=['coup_de_poing', 'coup_de_poing_2', 'coup_de_pied'])
            yield from C.recule(X, 50.0)
            X.pose('pret_poings')
            yield 6

        def a_devine():                                                  # devant, derrière, au-dessus : Erzo a deviné
            yield from C.teleport(X, devant=E)
            yield 3
            yield from C.teleport(X, derriere=E)
            yield 3
            yield from C.teleport(X, au_dessus=E, ecart=60.0)
            C.plan('PR', E, X, cadre='corps', hc=8.0, roll=-3.0, note='Erzo a deviné')
            yield from C.frappe(X, E, 'pietinement_pique', pw=3, res='block', recup=0, pousse=0.0, glisse=9999.0)
            E.pose('p_absorbe')
            yield 3
            yield from C.frappe(E, X, 'p_epaule', pw=2, reaction=dict(kind='envol', vx=11.0, vy=3.6, fin='pieds'), recup=3)
            yield from C.retombe(E)
            yield from C.attendre(X)
            C.plan('GP', X, dur=16, dx=0.06 * X.face, note='il ne s\'y attendait pas')
            X.pose('pret_poings')
            yield 16
            garde(X)

        def a_ping_pong():                                               # projeté d'un côté, cueilli de l'autre, renvoyé
            yield from C.frappe(X, E, 'coup_de_poing_fort', pw=4, reaction=dict(kind='envol', vx=19.0, vy=6.0, releve=False))
            yield 4
            yield from C.teleport(X, derriere=E, ecart=40.0)
            yield from C.frappe(X, E, 'coup_de_pied', pw=3, reaction=dict(kind='envol', vx=17.0, vy=5.5, releve=False), glisse=9999.0,
                                recup=1)
            yield 4
            yield from C.teleport(X, derriere=E, ecart=40.0)
            yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, reaction=dict(kind='envol', vx=13.0, vy=5.0, releve=False),
                                glisse=9999.0, recup=2)
            yield from C.retombe(X)
            yield from releve_garde(E, X, sol=14)

        def a_course():                                                  # trois passages à toute vitesse ; au 3e, Erzo frappe… trop tard
            yield from ecarte(X, E, 120.0, dur=7)
            C.plan('PD', E, X, hc=12.0, note='trois passages')
            for i in range(3):
                s = 1 if E.x > X.x else -1
                t = D.go(C.geste(E, 'grand_direct')) if i == 2 else None
                yield from C.frappe(X, E, 'dash_flamme', pw=2 if i < 2 else 3, glisse=9999.0, recup=0,
                                    reaction=dict(kind='recul', dist=8, dur=4) if i < 2 else dict(kind='sol', releve=False))
                C._libere(X); C._joue(X, 'run', fps=26, loop='loop', air=False); X.face = s
                X.trail_n = 4; X.trail_alpha = 0.45; X.trail_step = 1
                yield from C.glisse(X, dx=(E.x + s * 120.0) - X.x, dur=6, courbe='out3', poussiere=True)
                X.trail_n = 0; X.look(E); C._pose(X, 'skid')
                yield 4
                if t is not None: yield from D.join(t)
            garde(X)
            yield from releve_garde(E, X, sol=10)

        def a_genou_terre():                                             # un genou à terre ; l'autre approche en marchant
            yield from C.frappe(X, E, 'coup_de_poing_2', pw=1, recup=1, pousse=6.0, vite=1.2)
            yield from C.frappe(X, E, 'coup_de_pied', pw=3, reaction=dict(kind='sol', releve=False, glisse=18.0))
            yield from C.attendre(E)
            yield from C.recule(X, 54.0)
            E.play('reception_lourde_poings_au_sol', fps=6, loop='once')      # il se redresse, un genou à terre
            C.plan('PR', E, hc=7.0, dx=-0.1 * E.face, pousse=0.04, note='un genou à terre')
            yield 18
            C.plan('PM', X, cadre='corps', dx=0.1 * X.face, note='il approche en marchant')
            X.look(E); X.play('marche', fps=10, loop='loop')
            s = 1 if E.x > X.x else -1
            yield from C.glisse(X, dx=(E.x - s * 32.0) - X.x, dur=26, courbe='lin')
            X.pose('rire_narquois')
            C.plan('PR', E, X, cadre='corps', hc=8.0, note='il le toise')
            garde(E); E.look(X)
            yield 10
            C.auto(coupe=False)
            yield from C.esquive(X, E, 'p_uppercut', sens='arriere', dist=30.0)      # l'uppercut d'Erzo ne trouve que du vent
            yield from C.retombe(E)
            yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, reaction=dict(kind='recul', dist=46, dur=12, poussiere=True))
            yield from C.attendre(E)
            garde(E); face(E, X)

        ordre = nomme([(170, a_eclair), (36, lambda: respire(n=30)), (190, a_traverse), (150, a_balayette),
                       (50, lambda: respire(n=44)), (130, a_erzo_charge), (190, a_pluie), (90, a_dessus), (190, a_ping_pong),
                       (46, lambda: respire(n=40)), (190, a_lanceur), (90, a_profondeur), (200, a_course),
                       (52, lambda: respire(n=46)), (190, a_trois_esquives), (150, a_saisie_ratee), (220, a_genou_terre),
                       (100, a_bloque_tout), (50, lambda: respire(n=44)), (110, a_feinte), (90, a_echange), (70, a_devine)])
        yield from remplis(64.0, ordre)
        D.mark('fin_couplet1')

        # =========================================================================================== 3. la suite d'Evan (64 – 69,8 s)
        yield from replace(-62.0, 0.0, dur=10)
        yield from respire(m=65.0)
        yield from ecarte(X, E, 104.0, dur=9)                           # il prend du champ
        C.plan('PM', E, X, note='il recule : la suite d\'Evan')
        yield from jq(65.9)
        yield from C.saut(X, h=13.0, dur=9)                             # 13 : petit saut
        garde(X)
        C.plan('TGP', (X.x, 4.0, 0.0), cadre='corps', dur=13, note='son pied')      # 14 : Erzo reconnaît le mouvement du pied
        poussiere(X.x + 4 * X.face, 0.3)
        yield 13
        C.plan('TGP', E, cadre='tete', dur=14, dx=-0.06 * E.face, note='Erzo l\'a vu')
        yield 6
        E.pose('p_absorbe')
        yield from C.glisse(E, dx=-7.0 * E.face, dur=8)                  # il se décale AVANT que Tango démarre
        C.plan('PM', E, X, hc=10.0, pousse=0.06, note='le direct')
        k_renvoi = pre(E, 'p_renvoi')
        yield from jq(69.8, k_renvoi + 15 + pre(X, 'coup_de_poing_fort') + 14)
        # accélération + direct au visage : il arrive sur la garde d'Erzo
        yield from C._fonce(X, E, marge=44.0)
        yield from C.frappe(X, E, 'coup_de_poing_fort', pw=3, res='block', glisse=9999.0, pousse=9.0, recup=0)
        fige(X, 'coup_de_poing_fort')
        yield from C.attendre(E)
        E.pose('p_absorbe')                                              # 15 : il absorbe, les deux pieds au sol
        poussiere(E.x - 6 * E.face, 0.5, sens=-E.face)
        C.plan('PR', E, X, cadre='corps', roll=-3.0, note='il absorbe')
        yield from a_temps(69.8, E, X, 'p_renvoi', pw=5, reaction='aucune', recup=5, plan=None)      # … et renvoie l'élan dans le ventre
        D.mark('renvoi')
        # 16 : à travers les bancs, jusqu'au mur
        C.plan('PD', X, cadre='corps', w=14.0, note='à travers les bancs')

        def bancs():
            for b in B:
                while X.d < b['d'] - 12: yield 1
                C.casse(b, 0.9); R.coup(1.0, 0.0, 0.5)
        D.go(bancs())
        X.face = -1
        yield from C.vol(X, MUR[0], MUR[1], d=545.0, dur=25, arc=26.0, rot=12.0)
        C.choc_decor(MUR[0], MUR[1] + 18.0, d=556.0, force=1.0, mur=True)
        C.plan('PL', (MUR[0], MUR[1] - 8.0, 556.0), cadre='corps', roll=4.0, note='le mur')
        yield 5
        yield from C.vol(X, MUR[0], 0.0, d=508.0, dur=11, courbe='in', trainee=False)
        C.prof = 508.0
        poussiere(MUR[0], 1.0, d=508.0); C.son('chute', 0.8, at=MUR[0])
        X.air = False; C._pose(X, 'down')
        yield from jq(71.4)

        # =========================================================================================== 4. pré-refrain 1 (70 – 79 s)
        C.plan('PR', E, hc=8.0, dx=0.13, pousse=0.04, note='Erzo, les deux pieds au sol')      # 17
        garde(E); E.face = -1
        yield 24
        C.plan('GP', (E.x, 5.0, 0.0), cadre='corps', dur=14, note='ses pieds')
        yield 14
        # Tango revient dans la poussière
        yield from C.releve(X)
        X.face = -1
        X.play('marche', fps=10, loop='loop')
        C.plan('PM', X, cadre='corps', w=6.0, note='il revient dans la poussière')
        for i in range(3): C.effet('poussiere', MUR[0] - 10 * i, C.sol, 0.9, sens=0, d=508.0 - 60 * i, delay=4 * i)
        x1 = E.x - 78.0
        yield from C.glisse(X, dx=x1 - X.x, dd=-508.0, dur=max(20, reste(74.5)), courbe='io')
        C.prof = 0.0
        garde(X); face(E, X)
        C.auto()
        # 18 : rafale (Erzo recule), puis coup de pied haut… bloqué de l'avant-bras, jambe tenue
        for mv in ('coup_de_poing', 'coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'):
            yield from C.frappe(X, E, mv, pw=1, res='block', recup=1, pousse=8.0, vite=1.3)
        yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, res='block', recup=0, pousse=0.0)
        fige(X, 'coup_de_pied_haut')
        yield from C.attendre(E)
        E.look(X); E.pose('p_saisie')
        C.plan('PR', E, X, cadre='corps', roll=3.0, pousse=0.05, note='il tient sa jambe')
        X.jit = 0.5
        yield from jq(77.5)
        E.play('p_tire', fps=30, loop='once'); C.son('whoosh2', 0.6, at=E)          # il le tire à lui
        C._pose(X, 'hurt'); X.jit = 0.0
        yield from C.glisse(X, dx=-10.0 * (1 if X.x > E.x else -1), dur=8)
        C.plan('PM', E, X, note='refrain')

        # =========================================================================================== 5. refrain 1 (79 – 108,4 s)
        # 20 : crochet au corps, direct au visage, feinte, uppercut
        yield from a_temps(79.0, E, X, 'p_crochet', pw=3, reaction=dict(kind='recul', dist=10, dur=5), recup=2)
        D.mark('refrain1')
        C.auto(coupe=False)
        yield from C.frappe(E, X, 'p_direct', pw=2, recup=1, pousse=9.0)
        E.play('p_crochet', fps=30, loop='once'); C._libere(X); C._pose(X, 'guard')      # la feinte : il lève sa garde…
        yield 6
        yield from C.frappe(E, X, 'p_uppercut', pw=4, reaction=dict(kind='haut', hauteur=64.0, flotte=8), recup=4)   # … pour rien
        yield from C.retombe(E)
        yield from C.attendre(X)

        def b_renvoi():                                                  # son direct lui revient dans la figure
            yield from ecarte(X, E, 70.0, dur=6)
            yield from C.redirige(E, X, 'coup_de_poing_fort', pw=2)
            yield from C.frappe(E, X, 'grand_direct', pw=3, reaction=dict(kind='recul', dist=42, dur=11, poussiere=True))

        def b_avance():                                                  # Erzo avance sous les coups sans broncher
            C.plan('PR', E, X, cadre='corps', hc=9.0, note='Erzo avance sous les coups')
            for mv in ('coup_de_poing', 'coup_de_pied'):
                yield from C.frappe(X, E, mv, pw=1, res='block', recup=1, pousse=0.0, vite=1.2)
            C.auto(coupe=False)
            yield from C.combo(E, X, ['p_coude', 'p_genou', 'p_epaule'], pw=2, pw_fin=3, fin='recul', vite=1.1)

        def b_dos():                                                     # dans son dos ? il pivote et le cueille du pied
            yield from C.teleport(X, derriere=E)
            yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, reaction=dict(kind='envol', vx=14.0, vy=4.0, fin='pieds'), recup=3)
            yield from C.attendre(X)
            garde(E); face(E, X)

        def b_seisme():                                                  # les deux poings dans le sol : la cour se soulève
            yield from ecarte(X, E, 74.0, dur=6)
            C.plan('PR', E, cadre='corps', hc=7.0, roll=2.0, note='les deux poings dans le sol')
            yield from C.geste(E, 'p_marteau', tenir=2)
            xs = E.x + 16.0 * E.face
            C._crash(xs, 0.9)
            C.plan('PM', E, X, hc=8.0, note='la cour se soulève')
            s = 1 if X.x > E.x else -1
            for i in range(1, 4):
                C.effet('debris', xs + s * 20.0 * i, C.sol + 2.0, 0.5, delay=2 * i); C.effet('poussiere', xs + s * 20.0 * i, C.sol, 0.7, delay=2 * i)
            decor2.degat(D, xs + s * 30.0, 'fissure', 60.0)
            C._libere(X)
            S.act(X, C._r_haut(X, s, hauteur=34.0, dx=4.0, montee=6, flotte=12))
            yield 5
            C.auto(coupe=False)
            yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, reaction=dict(kind='envol', vx=16.0), recup=3)
            yield from C.retombe(E)

        def b_pique():                                                   # il plonge : dévié dans le sol
            yield from ecarte(X, E, 60.0, dur=6)
            yield from C.saut(X, x=X.x, y=58.0, h=14.0, dur=9, atterrit=False)
            yield from C.redirige(E, X, 'coup_en_pique', pw=3, reaction=dict(kind='bas', angle=62.0, vitesse=15.0))

        def b_bloc():                                                    # un pavé de la cour dans la figure… et Erzo derrière
            yield from ecarte(X, E, 96.0, dur=7)
            s = 1 if X.x > E.x else -1
            bl = C.bloc(E.x + s * 15.0, 7.0, 0.0, 12.0)
            C.effet('debris', bl['x'], 4.0, 0.5); C.son('craque', 0.7, at=bl['x'])
            C.plan('PR', E, cadre='corps', hc=8.0, dx=0.1 * s, note='un pavé de la cour')
            yield 4
            E.play('coup_de_pied_avant', fps=14, loop='once')
            yield pre(E, 'coup_de_pied_avant')
            C.son('coup3', 0.9, at=E, coup=3); C.effet('choc', bl['x'], 12.0, 0.6, 'fire', 0.0)
            C.plan('PM', E, X, note='le pavé vole')
            kx = pre(X, 'coup_de_poing_fort'); n = max(kx + 1, 9)
            x0b, x1b = bl['x'], X.x - s * 20.0

            def vole():
                for i in range(1, n + 1):
                    u = i / n
                    C.bouge(bl, x=x0b + (x1b - x0b) * u, y=7.0 + 13.0 * u + 10.0 * 4 * u * (1 - u), rot=34.0 * i * s)
                    yield 1
                C.casse(bl, 0.9, sens=-s); R.coup(float(s), 0.0, 0.5)
            t = D.go(vole())
            yield n - kx
            X.play('coup_de_poing_fort', fps=S.move_def(X, 'coup_de_poing_fort')['fps'], loop='once')      # il pulvérise le pavé…
            yield from D.join(t)
            C.auto(coupe=False)
            yield from C.frappe(E, X, 'p_direct', pw=3, reaction=dict(kind='recul', dist=44, dur=11, poussiere=True))      # … Erzo est derrière

        def b_saisie():                                                  # poing attrapé, tiré, chassé
            yield from C.frappe(X, E, 'coup_de_poing', pw=1, res='block', recup=0, pousse=0.0)
            fige(X, 'coup_de_poing')
            yield from C.attendre(E)
            E.look(X); E.play('p_saisit', fps=30, loop='once'); C.son('garde', 0.6, at=E)
            X.jit = 0.4
            yield 9
            E.play('p_tire', fps=30, loop='once'); C._pose(X, 'hurt'); X.jit = 0.0
            yield from C.glisse(X, dx=-8.0 * (1 if X.x > E.x else -1), dur=7)
            yield from C.frappe(E, X, 'p_chasse', pw=4, reaction=dict(kind='envol', vx=19.0))

        def b_tete():                                                    # deux coups sur sa garde, un coup de tête, il titube
            for mv in ('coup_de_poing_2', 'crochet_trainee'):
                yield from C.frappe(X, E, mv, pw=1, res='block', recup=1, pousse=3.0, vite=1.25)
            yield from C.frappe(E, X, 'p_coup_de_tete', pw=3, reaction=dict(kind='recul', dist=12, dur=5))
            yield from C.attendre(X)
            X.pose('blesse_debout')
            yield 12
            yield from C.frappe(E, X, 'grand_direct', pw=4, reaction=dict(kind='envol', vx=17.0))

        ordre = nomme([(60, b_renvoi), (80, b_avance), (70, b_dos), (30, lambda: respire(n=26)), (120, b_seisme), (90, b_pique),
                       (130, b_bloc), (36, lambda: respire(n=30)), (160, b_saisie), (130, b_tete)])
        yield from remplis(103.0, ordre)
        yield from respire(m=103.5)
        if abs(X.x - E.x) > 48: yield from ecarte(E, X, 40.0, dur=6)
        # uppercut : Tango projeté vers le ciel ; Erzo bondit et le ramène au sol
        yield from jq(104.49, pre(E, 'p_uppercut'))
        yield from C.lanceur(E, X, 'p_uppercut', pw=4, hauteur=150.0, flotte=140, suit=True)
        D.mark('ciel')
        coups = ['p_coude', 'p_direct', 'p_coude', 'p_direct', 'p_coude']
        k = 0
        while reste(107.72) > 26:
            yield from C.frappe(E, X, coups[k % len(coups)], pw=1 + (k % 2), vite=1.2, recup=2,
                                reaction=dict(kind='flotte', dx=6.0, dy=4.0, tenue=90))
            k += 1
            yield 3
        yield from a_temps(107.72, E, X, 'p_direct', pw=3, recup=2, reaction=dict(kind='flotte', dx=8.0, dy=5.0, tenue=90))
        yield from jq(108.26, pre(E, 'p_marteau'))
        yield from C.smash(E, X, 'p_marteau', pw=5, ralenti=None, angle=66.0, releve=False, rebond=False)
        D.mark('ecrase')

        # =========================================================================================== 6. la respiration (108,4 – 111 s)
        yield from C.attendre(X)
        C.plan('PD', X, hc=150.0, cadre='sol', note='le cratère, vu d\'en haut')
        mus(-3.0)
        yield F.bg(21, pos='cri') - 8                                   # Darky : « OH PUTAIN ! »
        As.pose('rictus_se_reprend')                                    # 22 : Ashura sourit, dans les débris
        C.plan('GP', As, dx=-0.06, pousse=0.05, note='Ashura sourit')
        yield from F.L(23, acteur=As, pause=2, pos='bas')               # « Il l'a fait. »
        mus(0.0)

        # =========================================================================================== 7. fin du refrain (111 – 123 s)
        garde(E)
        E.look(X)
        C.plan('PM', X, cadre='corps', hc=10.0, note='il se relève, fou de rage')
        yield from C.releve(X)
        X.look(E); X.pose('charge_poings')
        C.effet('onde', X.x, C.sol, 0.8, sol=True); C.son('onde', 0.7, at=X); R.coup(0.0, 0.4, 0.5)
        yield 10
        C.auto()

        def c_sauvage():                                                 # il frappe n'importe comment : tout revient
            yield from C.frappe(X, E, 'combo_poings', pw=1, res='block', recup=1, pousse=8.0, vite=1.3)
            yield from C.redirige(E, X, 'coup_de_poing', pw=2)

        def c_pied():
            yield from C.frappe(X, E, 'coup_de_pied_haut', pw=2, res='block', recup=1)
            yield from C.frappe(E, X, 'p_coude', pw=2, recup=1, pousse=8.0)
            yield from C.frappe(E, X, 'p_genou', pw=3, reaction=dict(kind='recul', dist=30, dur=9, poussiere=True))

        def c_tp():                                                      # trois apparitions ; Erzo n'a pas bougé
            C.plan('PM', E, cadre='corps', hc=30.0, note='il apparaît partout')
            E.pose('colere_garde_face')
            yield from C.teleport(X, devant=E)
            yield 2
            yield from C.teleport(X, derriere=E)
            yield 2
            yield from C.teleport(X, devant=E)
            C.auto(coupe=False)
            yield from C.redirige(E, X, 'coup_de_pied', pw=3)

        def c_clash():                                                   # poing contre poing : c'est le faux Evan qui recule
            yield from ecarte(X, E, 120.0, dur=7)
            yield from C.clash(E, X, 'grand_direct', 'coup_de_poing_fort', pw=4, ralenti='leger', recul=30.0)
            yield from C.attendre(E, X)
            yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, reaction=dict(kind='recul', dist=40, dur=11, poussiere=True))

        def c_rage():                                                    # il se charge de colère : Erzo ne recule plus
            C.plan('PR', X, cadre='corps', hc=10.0, pousse=0.06, note='la rage')
            C._libere(X); X.look(E); X.play('charge_poings_serres', fps=10, loop='once')
            C.effet('onde', X.x, C.sol, 0.7, sol=True); C.son('charge', 0.6, at=X)
            yield 14
            C.auto()
            for mv in ('rafale_de_poings', 'combo_poings'):
                yield from C.frappe(X, E, mv, pw=2, res='block', recup=1, pousse=2.0, vite=1.25)
            yield from C.frappe(E, X, 'p_crochet', pw=2, recup=1, pousse=6.0)
            yield from C.frappe(E, X, 'grand_direct', pw=3, reaction=dict(kind='recul', dist=40, dur=11, poussiere=True))

        def c_plie():                                                    # plié en deux ; Erzo attend qu'il se redresse
            yield from C.frappe(E, X, 'p_genou', pw=3, reaction='aucune', recup=2)
            C._libere(X); X.play('touche_ventre', fps=8, loop='once')
            C.plan('GP', X, dx=0.05 * X.face, pousse=0.05, note='plié en deux')
            yield 16
            C.plan('PR', E, hc=9.0, dx=-0.1 * E.face, note='Erzo attend')
            garde(E); E.look(X)
            yield 12
            C.auto()
            yield from C.frappe(X, E, 'uppercut_pied_montant', pw=3, res='block', recup=1, pousse=4.0)
            yield from C.retombe(X)
            yield from C.frappe(E, X, 'p_coup_de_tete', pw=3, reaction=dict(kind='recul', dist=30, dur=9, poussiere=True))

        yield from remplis(121.3, [(60, c_sauvage), (110, c_rage), (60, c_pied), (60, c_tp), (96, c_plie), (80, c_clash)])
        yield from respire(m=121.8)
        if abs(X.x - E.x) > 50: yield from ecarte(E, X, 42.0, dur=6)
        yield from a_temps(123.0, E, X, 'p_direct', pw=4, reaction='aucune', recup=10, plan=None)       # en plein visage
        D.mark('visage')
        # 24 : le déguisement se fissure, un œil vert
        tk = sprites.sheet('tango'); ek = sprites.sheet('evan2')

        def montre(cle, nom, k=0):
            X.char = cle; X.sh = tk if cle == 'tango' else ek; X.mid = X.sh.stand_h * 0.48
            X.skin = None if cle == 'tango' else 'faux_evan'
            X.pose(nom, k)

        def fissure(n, a, b):
            for i in range(n):
                montre('tango', 'touche', 0)
                C.effet('eclair', X.x, X.y + 24.0, 0.5, 'green', 0.0); C.son('eclair', 0.45, at=X)
                yield a
                montre('evan2', 'touche_leger', 1)
                yield b
        C.plan('GP', X, dx=0.05, pousse=0.08, roll=-4.0, note='le déguisement se fissure')
        yield from fissure(3, 2, 5)

        # =========================================================================================== 8. transition (124 – 134 s)
        yield from jq(124.3)
        C.plan('PM', X, cadre='corps', hc=14.0, pousse=0.04, note='il se débarrasse du déguisement')     # 25
        C._libere(X)
        yield from C._r_recul(X, 1 if X.x > E.x else -1, 26, 10, poussiere=True, garde=False)
        montre('evan2', 'blesse_debout')
        yield 12
        n = 0
        while reste(127.6) > 0:
            pas = max(1, 5 - n // 3)
            montre('tango', 'colere_poings'); C.effet('eclair', X.x, X.y + 20.0, 0.6, 'green', 0.0)
            if n % 2 == 0: C.son('eclair', 0.4, at=X)
            yield pas
            if reste(127.6) <= 0: break
            montre('evan2', 'blesse_debout')
            yield pas
            n += 1
        C.devient(X, 'tango', **REG_T); C.pantin(X); X.skin = None       # Tango, lui-même
        X.look(E); X.pose('hurle')
        D.flash(5, color=(120, 255, 140), alpha=0.75)
        C.effet('onde', X.x, X.y + 18.0, 1.1, 'green', 0.0); C.effet('onde', X.x, C.sol, 1.0, sol=True)
        C.effet('debris', X.x, X.y + 18.0, 0.8, pal='cristal'); C.son('explosion1', 0.8, at=X); C.son('onde', 0.7, at=X)
        R.coup(0.0, 0.5, 0.9); decor2.choc(D, X.x, 0.0, 0.8)
        yield 20
        C.plan('PR', E, hc=10.0, dx=-0.1 * E.face, dur=20, note='Erzo le regarde')
        garde(E); E.look(X)
        yield 20
        X.pose('tete_baissee_regard_noir')
        C.plan(27.0, X, cadre='tete', dx=0.06 * X.face, pousse=0.05, note='Tango')
        mus(-4.0)
        yield from F.L(26, acteur=X, pause=4, pos='bas')                # « C'est bon, j'ai compris. »
        mus(0.0)
        yield from replace(-34.0, 34.0, dur=10)
        yield from respire(m=133.2)
        garde(E, X); face(E, X)
        X.pose('accroupi_pret_a_bondir')
        poussiere(X.x, 0.4)

        # =========================================================================================== 9. couplet 2 (134 – 158 s)
        # 27 : il vise les jambes ; Erzo perd l'équilibre ; frappé en plein vol, propulsé contre le mur
        yield from jq(134.0, pre(X, 'p_balayage') + 1)
        C.auto()
        yield from C.frappe(X, E, 'p_balayage', pw=2, reaction='aucune', recup=2, glisse=9999.0)
        D.mark('balayage')
        C._libere(E); E.air = True; E.pose('vacille_bras_ecartes_a', 1)
        dE = 1 if E.x > X.x else -1
        yield from C.glisse(E, dx=5.0 * dE, dy=17.0, dur=7, courbe='out3')
        yield from C.frappe(X, E, 'p_genou', pw=4, reaction='aucune', recup=3)
        C.plan('PD', E, cadre='corps', w=14.0, note='Erzo vers le mur')
        WX, WY = -218.0, 96.0
        E.face = 1
        yield from C.vol(E, WX, WY, d=545.0, dur=22, arc=22.0, rot=-12.0, pose='hurt')
        C.choc_decor(WX, WY + 16.0, d=556.0, force=1.0, mur=True)
        C.plan('PL', (WX, WY - 6.0, 556.0), cadre='corps', roll=-4.0, note='le mur')
        yield 5
        yield from C.vol(E, WX, 0.0, d=508.0, dur=11, courbe='in', trainee=False, pose='hurt')
        C.prof = 508.0
        poussiere(WX, 1.0, d=508.0); C.son('chute', 0.8, at=WX)
        E.air = False; E.pose('tombe_assis_sonne', 4)
        C.prof = 0.0
        yield from C.retombe(X)
        garde(X); X.face = -1
        X.pose('sourire_carnassier')
        C.plan(27.0, X, cadre='tete', dx=0.06 * X.face, pousse=0.04, note='Tango')
        mus(-4.0)
        yield from F.L(28, acteur=X, pause=2, pos='bas')                # « T'as besoin d'avoir les pieds au sol, hein ? »
        mus(0.0)
        # Erzo se relève et revient en courant
        C.plan('PM', E, cadre='corps', w=8.0, note='Erzo revient')
        C.prof = 508.0
        yield from C.releve(E)
        C.prof = 0.0
        E.face = 1; E.play('sprint', fps=22, loop='loop')
        X.play('idle_fait_signe_viens', fps=10, loop='once')
        x1 = X.x - 70.0
        yield from C.glisse(E, dx=x1 - E.x, dd=-508.0, dur=30, courbe='io', poussiere=True)
        garde(E, X); face(E, X)
        C.auto()
        # 29 : il tente de dévier le nouveau coup… mais Tango l'envoie plus haut
        t = D.go(C.geste(E, 'p_devie'))
        yield from C.frappe(X, E, 'p_direct', pw=1, res='whiff', glisse=9999.0, recup=0, vite=1.3)      # la feinte
        yield from D.join(t)
        yield from C.lanceur(X, E, 'p_uppercut', pw=4, hauteur=132.0, flotte=120, suit=True)
        D.mark('en_l_air')
        # 30 : poursuite dans les airs, d'un bâtiment à l'autre (impacts sur les accents)
        vols = [(147.63, 'p_circulaire', (250.0, 200.0, 330.0), 12.0), (150.14, 'p_talon', (-230.0, 150.0, 430.0), -12.0),
                (152.65, 'p_coude', (40.0, 250.0, 250.0), 12.0)]
        k = 0
        coups_t = ['p_direct', 'p_genou', 'p_coude', 'p_direct_ar']
        for (m, mv, (vx, vy, vd), rot) in vols:
            while reste(m) > 30 + pre(X, mv):
                yield from C.frappe(X, E, coups_t[k % len(coups_t)], pw=1 + (k % 2), vite=1.25, recup=2,
                                    reaction=dict(kind='flotte', dx=5.0, dy=3.0, tenue=90))
                k += 1
                yield 3
            yield from a_temps(m, X, E, mv, pw=4, reaction='aucune', recup=2)
            C.plan('PD', E, cadre='corps', w=13.0, libre=True, note='projeté dans les airs')
            E.face = 1 if vx < E.x else -1
            t = D.go(C.vol(E, vx, vy, d=vd, dur=13, arc=14.0, rot=rot, pose='hurt'))
            yield 5
            # Tango le rattrape (vitesse : rémanence), déjà là quand Erzo arrive
            C._libere(X); X.air = True; X.pose('p_vol_poing'); X.trail_n = 5; X.trail_alpha = 0.5; X.trail_step = 1
            C.son('dash', 0.6, at=X)
            sx = 1 if vx > X.x else -1
            X.face = sx
            yield from C.glisse(X, dx=(vx + sx * 30.0) - X.x, dy=(vy + 4.0) - X.y, dd=vd - X.d, dur=8, courbe='io')
            X.trail_n = 0; X.look(E)
            yield from D.join(t)
            C.prof = vd
        # dernier coup : vers l'école ; Erzo plante ses gants dans l'angle du corps central (brique)
        yield from a_temps(154.6, X, E, 'p_circulaire', pw=4, reaction='aucune', recup=2)
        MX, MY, MD = -183.0, 222.0, 553.0
        C.plan('PD', E, cadre='corps', w=13.0, note='vers le mur de l\'école')
        E.face = 1
        yield from C.vol(E, MX - 18.0, MY, d=MD, dur=14, arc=10.0, rot=0.0, pose=None)
        E.air = True; E.play('s_accroche_au_mur', fps=14, loop='once')
        yield from C.glisse(E, dx=18.0, dur=4)
        D.mark('mur')
        C.prof = MD

        def griffe(y, f=0.8):
            C.effet('etincelles', MX + 9.0, y + 22.0, f, 'white', 180.0); C.effet('debris', MX + 9.0, y + 20.0, 0.5 * f)
        griffe(MY); C.son('craque', 0.8, at=MX); R.coup(1.0, 0.0, 0.5)
        C.plan('GP', (MX + 4.0, MY + 16.0, MD), cadre='corps', roll=3.0, pousse=0.06, note='ses gants plantés dans la brique')
        yield 22
        # Tango, en l'air, le regarde
        C._libere(X); X.air = True
        X.x, X.y, X.d = -330.0, 276.0, 470.0; X.face = 1; X.pose('levitation_bras_ecartes')
        C.plan('PM', X, cadre='corps', hc=260.0, pousse=0.04, note='Tango, en l\'air')

        # =========================================================================================== 10. pré-refrain 2 (158 – 166 s)
        def assaut(m, grimpe=28.0, recul=(-300.0, 40.0, 470.0), dur=14):
            """Tango fond sur le mur : son poing percute la brique à l'instant m ; Erzo vient de grimper"""
            yield from jq(m, dur)
            C.plan('PD', E, X, cadre='corps', note='assaut sur le mur')
            C._libere(X); X.air = True; X.face = 1; X.pose('p_vol_poing'); X.trail_n = 4; X.trail_alpha = 0.45; X.trail_step = 1
            C.son('dash', 0.7, at=X)
            ye = E.y

            def fuit():
                yield dur - 7
                E.play('grimpe', fps=20, loop='once')
                yield from C.glisse(E, dy=grimpe, dur=6, courbe='io')
                E.pose('s_accroche_au_mur', 2)
            t = D.go(fuit())
            yield from C.glisse(X, dx=(MX - 12.0) - X.x, dy=(ye + 6.0) - X.y, dd=MD - X.d, dur=dur, courbe='in')
            X.trail_n = 0
            C.choc_decor(MX + 8.0, ye + 24.0, d=MD + 3.0, force=0.9, mur=True)
            C.son('coup4', 0.9, at=X, coup=4)
            C.plan('PR', (MX, ye + 22.0, MD), cadre='corps', roll=4.0, dur=6, note='la brique éclate')
            X.jit = 0.5
            yield from D.join(t)
            yield 4
            X.jit = 0.0
            if recul:                                                    # il se dégage, reprend du champ
                X.pose('levitation_bras_ecartes')
                yield from C.glisse(X, dx=recul[0] - X.x, dy=(ye + recul[1]) - X.y, dd=recul[2] - X.d, dur=12, courbe='out3', arc=8.0)

        yield from assaut(158.01)
        yield from assaut(159.8, recul=(-420.0, 96.0, 400.0))
        # il prend tout son élan
        yield from jq(161.24)
        C.plan('PM', X, cadre='corps', pousse=0.05, note='il prend tout son élan')
        X.pose('cri_de_puissance')
        C.effet('onde', X.x, X.y + 18.0, 1.0, 'green', 0.0, d=X.d); C.son('aura', 0.7, at=X); C.son('onde', 0.6, at=X)
        R.coup(0.0, 0.3, 0.5)
        yield 22
        C.plan('PR', E, cadre='corps', dx=-0.12, pousse=0.04, note='Erzo, accroché, le voit venir')
        yield from jq(164.09, 16)
        # … et fonce : Erzo se laisse glisser, le poing de Tango reste planté dans la brique
        C.plan('PD', E, X, cadre='corps', note='la charge')
        C._libere(X); X.air = True; X.face = 1; X.pose('p_vol_poing'); X.trail_n = 6; X.trail_alpha = 0.5; X.trail_step = 1
        C.son('dash', 0.9, at=X); C.effet('vent', 0, 0, 0.8, 'white', 0.0, dur=16)
        ye = E.y

        def glisse_bas():
            yield 9
            E.pose('s_accroche_au_mur', 2)
            for i in range(6):
                if i % 2 == 0: griffe(E.y, 0.5)
                E.y -= 5.5
                yield 1
            C.son('craque', 0.6, at=MX)
        t = D.go(glisse_bas())
        yield from C.glisse(X, dx=(MX - 10.0) - X.x, dy=(ye + 8.0) - X.y, dd=MD - X.d, dur=16, courbe='in')
        X.trail_n = 0
        C.choc_decor(MX + 8.0, ye + 26.0, d=MD + 3.0, force=1.0, mur=True)
        decor2.degat(D, MX + 30.0, 'fissure', 70.0, y=ye + 26.0)
        C.son('coup4', 1.0, at=X, coup=4)
        D.mark('plante')
        yield from D.join(t)
        X.jit = 0.7
        C.plan('GP', (MX + 2.0, ye + 26.0, MD), cadre='corps', roll=-4.0, dur=11, note='son poing reste planté dans la brique')
        yield 11
        C.plan('PR', E, X, cadre='corps', roll=3.0, note='appui sur le mur')
        # 31 : Erzo s'appuie sur le mur et le renvoie vers le haut : Tango traverse l'horloge
        yield from a_temps(165.0, E, X, 'p_uppercut', pw=5, reaction='aucune', recup=3, plan=None)
        X.jit = 0.0
        D.mark('appui')
        C.plan('PD', X, cadre='corps', w=15.0, note='vers l\'horloge')
        X.face = 1
        yield from C.vol(X, 0.0, 362.0, d=552.0, dur=15, arc=10.0, rot=12.0)
        D.mark('horloge')
        decor2.degat(D, 0.0, 'mur', 52.0, y=372.0)
        decor2.degat(D, 96.0, 'fissure', 80.0, y=338.0)
        C.effet('explosion', 0.0, 372.0, 1.0, 'white', 0.0, d=556.0)
        C.effet('debris', 0.0, 372.0, 1.3, d=556.0); C.effet('etincelles', 0.0, 372.0, 1.0, 'white', 90.0, d=556.0)
        C.son('explosion2', 1.0, at=0.0); C.son('debris', 0.8, at=0.0); R.coup(1.0, 0.6, 1.0)
        decor2.choc(D, 0.0, 372.0, 1.0, profondeur=556.0)
        D.flash(3, alpha=0.6)
        X.visible = False
        C.plan('PL', (0.0, 366.0, 556.0), cadre='corps', roll=5.0, note='l\'horloge explose')
        yield from jq(166.2)

        # =========================================================================================== 11. refrain 2 (166 – 185,8 s)
        C.plan('PR', E, cadre='corps', hc=150.0, note='Erzo se lâche')
        E.face = 1; E.play('lache_le_mur', fps=14, loop='once')
        mus(-4.0)
        F.bg(32, acteur=E, pos='cri')                                    # « ÇA, ÇA MARCHE AUSSI ! »
        yield 16
        # 33 : ils retombent dans la cour
        C.plan('PD', E, cadre='corps', w=12.0, note='ils retombent dans la cour')
        X.visible = True; X.x, X.y, X.d = 20.0, 330.0, 540.0
        t = D.go(C.vol(X, 30.0, 0.0, d=0.0, dur=26, arc=20.0, rot=10.0, courbe='in'))
        E.play('chute', fps=10, loop='loop')
        yield from C.vol(E, -52.0, 0.0, d=0.0, dur=24, arc=26.0, pose=None, courbe='in', trainee=False)
        C.prof = 0.0
        E.air = False; E.y = C.sol; E.play('reception_lourde_poings_au_sol', fps=14, loop='once')
        C._crash(E.x, 0.6, cratere=False)
        yield from D.join(t)
        C._crash(X.x, 0.8); X.air = False; C._pose(X, 'down')
        mus(0.0)
        yield 10
        yield from C.releve(X)
        garde(E, X); face(E, X)
        C.auto()
        D.mark('refrain2')

        # 34 : longue série de coups rapprochés ; Erzo l'empêche de reprendre de la distance, Tango attaque par les côtés
        def d_rafale():
            yield from C.rafale(E, X, dur=38, coupsA=['p_direct', 'p_crochet', 'p_coude', 'p_genou'],
                                coupsB=['p_direct', 'p_ventre', 'p_coude', 'p_genou'])

        def d_cote():                                                    # par le côté (derrière)
            yield from C.tourne(X, E, dur=9)
            yield from C.frappe(X, E, 'p_chasse', pw=2, res='block', recup=1)
            yield from C.frappe(E, X, 'p_crochet', pw=2, recup=1, pousse=6.0)

        def d_cote2():                                                   # par le côté (devant) : Erzo le retient et cogne
            yield from C.tourne(X, E, dur=9, devant=True)
            yield from C.frappe(X, E, 'p_coude', pw=2, recup=1, pousse=5.0)
            yield from C.attendre(E)
            E.look(X); E.play('p_saisit', fps=30, loop='once'); C.son('garde', 0.6, at=E)       # il le retient
            C._libere(X); C._pose(X, 'hurt'); X.jit = 0.4
            yield 8
            X.jit = 0.0
            yield from C.frappe(E, X, 'p_coup_de_tete', pw=3, reaction=dict(kind='recul', dist=14, dur=6))

        def d_corps():
            yield from C.frappe(X, E, 'p_ventre', pw=2, recup=1, pousse=5.0)
            yield from C.frappe(X, E, 'p_circulaire', pw=2, res='block', recup=1)
            yield from C.frappe(E, X, 'p_coude', pw=2, recup=1, pousse=5.0)
            yield from C.frappe(E, X, 'p_genou', pw=2, recup=1, pousse=5.0)

        def d_clash():                                                   # poing contre poing
            yield from C.clash(E, X, 'p_direct', 'p_direct', pw=4, ralenti='leger', recul=22.0)
            yield from C.attendre(E, X)

        def d_saut():                                                    # Tango fauche : Erzo saute par-dessus et l'assomme
            kb = pre(X, 'p_balayage')

            def saute():
                yield max(0, kb - 4) + 1
                yield from C.saut(E, h=22.0, dur=10, atterrit=False)
            t = D.go(saute())
            yield from C.frappe(X, E, 'p_balayage', pw=1, res='whiff', recup=3, glisse=9999.0)
            yield from D.join(t)
            C._libere(E); E.air = False; E.y = C.sol
            yield from C.frappe(E, X, 'p_marteau', pw=3, reaction=dict(kind='recul', dist=10, dur=5), recup=2)

        def d_tient():                                                   # poignet tenu : trois directs
            yield from C.frappe(X, E, 'p_direct', pw=1, res='block', recup=0, pousse=0.0)
            fige(X, 'p_direct')
            yield from C.attendre(E)
            E.look(X); E.play('p_saisit', fps=30, loop='once'); C.son('garde', 0.6, at=E)
            yield 6
            for pw in (1, 2, 2):
                yield from C.frappe(E, X, 'p_direct', pw=pw, reaction='aucune', recup=1, vite=1.3, glisse=9999.0)
            yield from C.frappe(X, E, 'p_genou', pw=2, recup=1, pousse=8.0)              # il se dégage

        yield from remplis(176.6, [(64, d_rafale), (46, d_cote), (40, d_clash), (64, d_cote2), (46, d_saut), (44, d_corps),
                                   (70, d_tient)], marge=8)
        yield from C.attendre(E, X)
        yield from respire(m=176.4)
        # 35 : Erzo le coince contre son épaule, le projette au sol et le suit
        yield from C.frappe(E, X, 'p_epaule', pw=3, reaction='aucune', recup=1)
        D.mark('epaule')
        C._libere(X); C._pose(X, 'hurt'); X.jit = 0.5
        C.plan('PR', E, X, cadre='corps', roll=4.0, note='coincé contre son épaule')
        yield 7
        X.jit = 0.0
        sx = 1 if X.x > E.x else -1
        E.pose('p_marteau_bas')
        yield from C.vol(X, X.x + sx * 26.0, 0.0, dur=6, courbe='in', trainee=False)
        C._crash(X.x, 0.9); X.air = False; C._pose(X, 'down')
        C.plan('PM', E, X, hc=8.0, note='il bondit pour finir')
        yield 5
        C._libere(E); E.air = True; E.play('bond_poing_leve', fps=12, loop='once')
        C.son('whoosh2', 0.6, at=E)
        t_saut = D.go(C.glisse(E, dx=(X.x - sx * 8.0) - E.x, dy=58.0, dur=12, courbe='out3'))
        yield 6
        # 36 : derrière Tango, la corniche fendue par l'horloge lâche : les débris tombent sur Chann
        Ch.pose('tombee_assise')
        BY = 352.0; g = 2 * (BY - 44.0) / 39.0 ** 2
        blocs = [C.bloc(CHX - 12.0, BY, CHD + 26.0, 15.0), C.bloc(CHX + 12.0, BY + 26.0, CHD + 22.0, 11.0), C.bloc(CHX - 2.0, BY + 50.0, CHD + 28.0, 9.0)]
        C.effet('debris', CHX, BY, 0.9, d=556.0); C.son('craque', 1.0, at=CHX); C.son('grondement', 0.5, at=CHX, dur=1.6, fo=0.5)
        decor2.degat(D, CHX, 'mur', 40.0, y=BY - 8.0)
        st_b = dict(on=True, k=0)

        def chute_blocs():
            while st_b['on']:
                k = st_b['k'] = st_b['k'] + 1
                for i, b in enumerate(blocs):
                    kk = max(0, k - 2 * i)
                    C.bouge(b, y=(BY + 26.0 * i) - 0.5 * g * kk * kk, rot=kk * (3.0 + 1.5 * i), d=(CHD + 26.0) - 0.6 * kk)
                yield 1
        D.go(chute_blocs())
        C.plan('PD', (CHX, 230.0, CHD + 20.0), cadre='corps', roll=-3.0, w=9.0, note='la corniche lâche')
        yield 8
        C.plan('PM', (CHX, 34.0, CHD), cadre='corps', hc=8.0, pousse=0.05, note='Chann, dessous')
        Ch.pose('peur_mains_visage')
        yield 9
        yield from D.join(t_saut)
        C.plan('GP', E, dur=9, dx=-0.05 * E.face, note='Erzo les voit')
        E.face = 1
        yield 9
        # Erzo change la direction de son attaque : il traverse la cour (en profondeur) et pulvérise les débris
        C.plan('PD', E, cadre='corps', w=15.0, note='il change de direction')
        E.play('plongeon_poing_en_avant', fps=10, loop='once'); E.trail_n = 5; E.trail_alpha = 0.4; E.trail_step = 1
        C.son('dash', 0.9, at=E); C.effet('vent', 0, 0, 0.8, 'white', 0.0, dur=12)
        na = 12
        ka = st_b['k'] + na
        yb = BY - 0.5 * g * ka * ka                                      # où sera le premier bloc quand il arrive
        yield from C.glisse(E, dx=(CHX - 30.0) - E.x, dy=(yb - 16.0) - E.y, dd=(CHD + 10.0) - E.d, dur=na, courbe='in')
        E.trail_n = 0
        st_b['on'] = False
        C.prof = CHD + 10.0
        for b in blocs: C.casse(b, 1.0, sens=1)
        C.effet('choc', CHX - 10.0, yb, 1.0, 'fire', 0.0); C.effet('onde', CHX - 10.0, yb, 0.9, 'fire', 0.0)
        C.son('coup4', 1.0, at=E, coup=4); R.coup(1.0, 0.3, 0.9)
        C.image_impact(CHX - 10.0, yb, CHD + 10.0, dur=2)
        D.mark('debris')
        yield 4
        E.play('chute', fps=10, loop='loop')
        C.plan('PM', E, Ch, cadre='corps', hc=20.0, note='il retombe près de Chann')
        yield from C.glisse(E, dx=-16.0, dy=-E.y, dur=8, courbe='in')
        E.air = False; E.y = C.sol; E.play('atterrit', fps=16, loop='once')
        poussiere(E.x, 0.5)
        C.son('atterrit', 0.6, at=E)
        Ch.pose('assise')
        yield 5
        # 37 : Tango profite de l'ouverture : il lui attrape le bras, le frappe au ventre et l'écrase contre le béton
        C._libere(X); X.air = False; X.y = C.sol; X.d = E.d
        X.x = E.x - 38.0; X.face = 1
        C.effet('teleport', X.x, X.y + 17.0, 0.8, 'green', 0.0); C.son('tp_in', 0.7, at=X)
        X.trail_n = 4; X.trail_alpha = 0.5; X.trail_step = 1
        E.face = 1; E.pose('garde_profil_b')
        X.play('p_saisit', fps=30, loop='once')
        C.plan('PR', E, X, cadre='corps', roll=-4.0, note='il lui attrape le bras')
        yield 3
        X.trail_n = 0
        yield from C.glisse(X, dx=(E.x - 21.0) - X.x, dur=5)
        E.jit = 0.5; C.son('garde', 0.7, at=E)
        E.look(X)
        yield from jq(184.25, pre(X, 'p_ventre'))
        yield from C.frappe(X, E, 'p_ventre', pw=4, reaction='aucune', recup=2, glisse=9999.0, plan=None)
        E.jit = 0.0; E.pose('douleur_encaisse')
        D.mark('ventre')
        C.plan('PM', E, X, cadre='corps', hc=6.0, note='il l\'écrase')
        yield from a_temps(COUPE, X, E, 'p_ecrase', pw=5, reaction='aucune', recup=6, plan=None)
        D.mark('coupe')
        # 38 : la musique s'arrête net. On n'entend plus que la respiration d'Erzo.
        C._libere(E); E.air = False; E.y = C.sol; E.pose('ecrase_au_sol')
        poussiere(E.x - 10, 1.0, sens=-1); poussiere(E.x + 10, 1.0, sens=1)
        C.effet('debris', E.x, 3.0, 1.0); C.son('sol', 1.0, at=E); C.son('debris', 0.7, at=E)
        decor2.degat(D, E.x, 'cratere', 54.0, profondeur=E.d); decor2.choc(D, E.x, 0.0, 1.0, profondeur=E.d)
        R.coup(0.0, -1.0, 1.0)
        yield 3
        C.plan('PD', E, cadre='sol', hc=170.0, pousse=0.02, w=3.0, note='Erzo, écrasé contre le béton')
        X.pose('neutre_profil'); X.look(E)
        yield 34
        kit.sfx(D, 'voix/generique/essoufflement_homme_01', 0.9, at=E.x)
        yield 50
        C.plan('GP', E, cadre='corps', hc=30.0, pousse=0.03, w=3.0, note='sa respiration')
        kit.sfx(D, 'voix/generique/halete_homme_01', 0.8, at=E.x)
        while D.f < D.N - 2: yield 1
        C.fin(); D.mark('fin')

    D.run(main())
    F.fin(sauf=(8, 17, 19, 25, 34, 38))
    kit.musique(D, musique_coupee(D.N), debut_s=0.0, db=-3.0, fondu_in=0.0, fondu_out=0.0, cles=st['mus'] + [(D.N + 1, st['mus'][-1][1])],
                credit="musique fournie par l'utilisateur : The Reason Gods Can Die (lancée à l'image %d, coupée net à %.1f s)" % (F0, COUPE))
    print('  [s29] temps musique : ' + ' '.join('%s=%.2f' % (k, (v - F0) / FPS) for k, v in sorted(D.marks.items(), key=lambda kv: kv[1])
                                              if not k.startswith('contact_') and not k.startswith('clash_')))
    for l in st['log']: print('   ', l)
    return D


if __name__ == '__main__':
    film3.run(build, 's29', workers=4)
