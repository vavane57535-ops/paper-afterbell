"""Scène 29 — GO ERZO ! Erzo contre Tango (déguisé en Evan, puis lui-même) sur « The Reason Gods Can Die ».
Version 3 (retours de l'utilisateur) : sprites ENTIERS des planches (plus de membres découpés), léger étirement à la frappe,
combat RAPIDE (aucune pause entre les échanges : celui qui encaisse se rétablit sur ses pieds, l'autre est déjà sur lui),
jamais deux fois de suite le même échange, caméra qui suit les poings. Combat calé sur la musique
(carte : assets/music/film3/reason_gods_can_die.sections.json) ; moteur : engine/combat3.py.
  python3 -I scenes3/s29_go_erzo.py build | png f1 f2 … | (rien : rendu complet)"""
import os, sys, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film3, combat3, decor2, paths, sprites
from engine.director import FPS

MP3 = 'assets/music/film3/reason_gods_can_die.mp3'
F0 = 285                 # image où la musique démarre (9,5 s : le face-à-face et les cris du poste de sécurité)
COUPE = 185.80           # la musique s'arrête net ici (fin du 2e refrain) : Erzo écrasé contre le béton
FIN = 6.4                # silence après la coupe (s)
DUREE = F0 / FPS + COUPE + FIN
CHX, CHD = 124.0, 512.0  # Chann, à terre au pied des marches de l'école (les débris de la façade tomberont sur elle)
MUR = (-92.0, 112.0)     # là où le faux Evan s'écrase dans la façade (x, y) ; les bancs sont sur sa trajectoire
X0V = -43.0              # d'où il part (x), à peu près : les bancs sont posés sur la ligne X0V -> MUR

# ---- les coups de chacun (images entières des planches ; ceux de Tango et la ruade d'Erzo : combat3.COUPS3)
COUPS = {
    'erzo': dict(vif=['direct_rapide_b', 'coup_de_pied_avant', 'grand_direct_b', 'direct_gauche'],
                 fort=['grand_direct', 'uppercut_enflamme', 'grand_direct_b', 'coup_de_pied_avant'],
                 air=['plongeon_poing_en_avant', 'grand_direct', 'coup_de_pied_avant'], lance='uppercut_tournoyant',
                 smash='e_pique', traverse='charge_enflammee'),
    'evan2': dict(vif=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_pied_haut'],
                  fort=['coup_de_poing_fort', 'coup_de_pied_haut', 'dash_flamme', 'coup_de_pied_arriere'],
                  air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], lance='uppercut_pied_montant',
                  smash='coup_en_pique', traverse='ball'),
    'tango': dict(vif=['t_direct', 't_revers', 't_pointe', 't_pied', 't_paume'],
                  fort=['t_paume', 't_charge', 't_direct', 't_revers'],
                  air=['t_direct', 't_revers', 't_paume'], lance=None, smash='t_marteau', traverse='t_dash'),
}
FACONS = {'erzo': ['baisse', 'cote', 'arriere', 'dos'], 'evan2': ['dos', 'saut', 'arriere', 'cote', 'baisse'],
          'tango': ['cote', 'baisse', 'dos', 'arriere', 'saut']}
BAISSE = {'erzo': ('accroupi_pret_a_bondir', 2), 'evan2': 'accroupi', 'tango': ('s_accroupit', 1)}
SAISIE = {'erzo': ('e_saisit', 1), 'tango': 't_saisit'}

REG_E = dict(coups_sol=COUPS['erzo']['vif'] + ['grand_direct'], coups_air=COUPS['erzo']['air'], lanceur='uppercut_tournoyant',
             smash='e_pique', scheme='fire', vitesse=18.0, garde='neutre_garde_profil', touche=('touche', 0), projete='touche',
             a_terre=('tombe_assis_sonne', 4), se_releve='releve_erzo', course='sprint', saut='bond_poing_leve', chute='chute',
             atterrit='atterrit', derape=('derape', 2), essouffle='assis_epuise', boule='bond_poing_leve')
REG_X = dict(coups_sol=COUPS['evan2']['vif'] + ['coup_de_poing_fort'], coups_air=COUPS['evan2']['air'],
             lanceur='uppercut_pied_montant', smash='coup_en_pique', scheme='blue', vitesse=22.0, homing=True,
             garde=('garde_bloque', 2), touche=('touche_leger', 1), projete=('touche_lourd_assis', 1),
             a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court', course='sprint', saut='saute',
             chute='tombe_bras_ecartes', atterrit='atterrit', derape=('derape', 3), charge='charge_poings_serres',
             essouffle=('epuise_a_genoux', 2), boule='boule_roule')
REG_T = dict(coups_sol=COUPS['tango']['vif'], coups_air=COUPS['tango']['air'], lanceur='t_paume', smash='t_marteau', scheme='green',
             vitesse=23.0, vole=True, garde=('garde', 0), touche=('touche', 0), projete='projete', a_terre=('a_terre', 0),
             se_releve='se_releve', course='t_dash', saut='saute', chute='t_chute', atterrit=('s_accroupit', 1),
             derape=('derape', 0), vol='t_vol')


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
    D, S = kit.scene(duree, vue='r2:cour:siege', lumiere='jour')
    F = film3.Film(D, 29)
    E = F.acteur('Erzo', x=-56, face=1)
    X = F.acteur('Evan', x=56, face=-1)                       # Tango sous les traits d'Evan (yeux rouges), puis lui-même
    X.skin = 'faux_evan'
    Ch = F.acteur('Chann', x=CHX, d=CHD, face=-1, pose='a_terre')
    As = F.acteur('Ashura', x=-612, d=236, face=1, pose='blesse_debout')      # à l'écart : le combat couvre toute la cour
    E.sh.add_anim('releve_erzo', ['r14_6', 'r11_23', 'r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=14)
    E.sh.add_anim('ecrase_au_sol', ['r7_20'], fps=1)
    X.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=14)
    st = dict(mus=[(0, 0.0)], log=[], k=0, dern=[], uses={}, dur={})
    rnd = random.Random(2929)
    rot = {}

    def main():
        C = combat3.Combat3(D, S, E, X, bornes=(-540, 540))
        C.regle(E, **REG_E)
        C.regle(X, **REG_X)
        R = C.real

        # ------------------------------------------------------------------------------------------ petits outils
        def T(m): return F0 + int(round(m * FPS))

        def reste(m): return T(m) - D.f

        def mt(): return (D.f - F0) / FPS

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
                C._libere(p); p.rot = 0.0; p.jit = 0.0; p.sx = p.sy = 1.0
                if p.y <= C.sol + 1: p.air = False
                C._pose(p, 'guard')

        def face(a, b):
            a.look(b); b.look(a)

        def autre(a): return X if a is E else E

        def cote(A, V): return 1 if V.x >= A.x else -1               # sens A -> V

        def fige(A, mv):
            """A reste sur l'image de contact de son coup (bras ou jambe tenu par l'autre)"""
            A.pose(mv, S.move_def(A, mv)['contact'])

        def tour(cle, liste):
            """élément suivant d'une liste, à tour de rôle (jamais deux fois de suite le même coup)"""
            i = rot.get(cle, 0); rot[cle] = i + 1
            return liste[i % len(liste)]

        def vif(a): return tour((a.char, 'vif'), COUPS[a.char]['vif'])

        def fort(a): return tour((a.char, 'fort'), COUPS[a.char]['fort'])

        def aerien(a): return tour((a.char, 'air'), COUPS[a.char]['air'])

        def pieds(vx=None, vy=None):
            """projeté, il se RÉTABLIT sur ses pieds en dérapant (pas de chute au sol : le combat ne s'arrête pas)"""
            return dict(kind='envol', vx=vx or rnd.uniform(11.0, 15.5), vy=vy or rnd.uniform(3.4, 4.8), fin='pieds')

        def recul(dist=None):
            return dict(kind='recul', dist=dist or rnd.uniform(32.0, 46.0), dur=9, poussiere=True)

        def fin_():
            return pieds() if rnd.random() < 0.6 else recul()

        def poussiere(x, f=0.6, d=None, sens=0):
            C.effet('poussiere', x, C.sol, f, sens=sens, **({} if d is None else dict(d=d)))

        def pret(*qui, maxi=6):
            """ceux-là sont LIBRES et au sol tout de suite : s'ils volent ou glissent encore, ils se rétablissent en dérapant"""
            n = 0
            while n < maxi and any(not C.libre(a) for a in qui):
                n += 1; yield 1
            ts = [D.go(C.retablit(a, autre(a), dist=14.0, dur=6)) for a in qui if (not C.libre(a) or a.y > C.sol + 1.0)]
            for t in ts: yield from D.join(t)
            for a in qui:
                a.rot = 0.0; a.jit = 0.0; a.sx = a.sy = 1.0; a.look(autre(a))

        def K(A, V, mv, pw=1, **kw):
            """coup rapide enchaîné (touche)"""
            kw.setdefault('recup', {1: 1, 2: 2}.get(pw, 3)); kw.setdefault('vite', 1.25 if pw <= 2 else 1.0)
            if 'reaction' not in kw:
                if V.y > C.sol + 6.0: kw['reaction'] = dict(kind='envol', vx=7.0, vy=2.6, fin='pieds')
                else: kw.setdefault('pousse', 7.0)
            yield from C.frappe(A, V, mv, pw=pw, **kw)

        def Bq(A, V, mv, pw=1, pousse=6.0, **kw):
            """coup rapide paré"""
            n = 0
            while V.y > C.sol + 6.0 and n < 16:
                n += 1; yield 1
            kw.setdefault('recup', 1); kw.setdefault('vite', 1.25)
            yield from C.frappe(A, V, mv, pw=pw, res='block', pousse=pousse, **kw)

        def replace(xe, xx, dur=9):
            """les deux regagnent en courant des positions données (remet le combat au milieu de la cour, sur le plan 0)"""
            yield from pret(E, X)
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

        def comble(m, A, V, av=0):
            """les dernières images avant un temps fort : A PRESSE V (coups parés) ; personne n'attend les bras ballants"""
            yield from pret(A, V)
            while reste(m) - av > 9:
                if abs(V.x - A.x) > 66.0 or abs(A.d - V.d) > 2.0:
                    C._aligne(A, V)
                    yield from C._fonce(A, V, marge=34.0)
                    A.look(V); C._pose(A, 'guard')
                    continue
                mv = vif(A)
                if pre(A, mv, 1.25) + 3 > reste(m) - av: break
                yield from Bq(A, V, mv, pousse=3.0)
            garde(A); A.look(V)

        def eruption(G, P, hauteur=88.0, flotte=40):
            """Tango lève les mains : le sol explose sous l'autre et l'envoie en l'air ; il le rejoint en volant"""
            C._libere(G); G.look(P); G.rot = 0.0; G.sx = G.sy = 1.0; G.pose('t_leve')
            C.son('explosion1', 0.8, at=P); C.son('onde', 0.6, at=P)
            C.effet('explosion', P.x, C.sol + 6.0, 0.7, 'green', 90.0); C.effet('onde', P.x, C.sol, 0.9, sol=True)
            C.effet('debris', P.x, C.sol + 3.0, 0.8); C.effet('eclair', P.x, C.sol + 20.0, 0.6, 'green', 0.0)
            decor2.degat(D, P.x, 'fissure', 40.0); R.coup(0.0, 0.6, 0.7)
            C._libere(P); C._pose_touche(P, G); P.flash(1, 0.8)
            S.act(P, C._r_haut(P, cote(G, P), hauteur=hauteur, dx=4.0, montee=7, flotte=flotte))
            yield 5
            yield from C.rejoint(G, P, dur=7)

        # ------------------------------------------------------------------------------------------ les ÉCHANGES
        # x_…(G, P) : G gagne l'échange, P le perd. Chacun dure une à deux secondes et s'enchaîne au suivant sans temps mort.
        def x_serie(G, P):                                               # deux ou trois coups vifs, un gros
            yield from pret(G, P)
            for i in range(rnd.choice((2, 2, 3))): yield from K(G, P, vif(G), 1 + (i % 2))
            yield from K(G, P, fort(G), 3, reaction=fin_(), recup=2, vite=1.1)

        def x_pare(G, P):                                                # P attaque : paré, paré, renvoyé
            yield from pret(P, G)
            garde(G)
            for i in range(rnd.choice((1, 2))): yield from Bq(P, G, vif(P))
            yield from C.renvoi(G, P, vif(P), fort(G), pw=3, reaction=fin_())

        def x_evite(G, P):                                               # P frappe fort : évité (jamais deux fois pareil), contré
            yield from pret(P, G)
            garde(G)
            yield from C.evite(G, P, fort(P), facon=tour((G.char, 'facon'), FACONS[G.char]), dist=36.0, pose=BAISSE[G.char], tenue=4)
            yield from K(G, P, fort(G), 3, reaction=fin_(), recup=2, vite=1.15)

        def x_croise(G, P):                                              # ils foncent, se croisent : un seul coup porte
            yield from pret(G, P)
            if abs(G.x - P.x) < 130.0:
                t = D.go(C.recule(P, 48.0, dur=5))
                yield from C.recule(G, 48.0, dur=5)
                yield from D.join(t)
            yield from C.croise(G, P, fort(G), fort(P), gagne=G, pw=3, reaction=pieds())

        def x_rafale(G, P):                                              # échange à toute vitesse, le dernier passe
            yield from pret(G, P)
            yield from C.rafale(G, P, dur=rnd.choice((18, 24, 30)), coupsA=COUPS[G.char]['vif'], coupsB=COUPS[P.char]['vif'])
            yield from K(G, P, fort(G), 3, reaction=fin_(), recup=2, vite=1.1)

        def x_lance(G, P):                                               # envoyé en l'air, frappé là-haut, renvoyé
            yield from pret(G, P)
            yield from K(G, P, vif(G), 1)
            if G.char == 'tango': yield from eruption(G, P, rnd.uniform(74.0, 92.0))
            else: yield from C.lanceur(G, P, COUPS[G.char]['lance'], pw=3, hauteur=rnd.uniform(70.0, 90.0), flotte=40)
            for i in range(rnd.choice((2, 3))):
                yield from K(G, P, aerien(G), 1 + (i % 2), reaction=dict(kind='flotte', dx=6.0, dy=3.5, tenue=30))
            if rnd.random() < 0.4:                                       # écrasé au sol, il se relève dans la foulée
                yield from C.frappe(G, P, COUPS[G.char]['smash'], pw=4, recup=2,
                                    reaction=dict(kind='bas', angle=60.0, vitesse=17.0, releve=False))
                t = D.go(C.retombe(G))
                yield from C.attendre(P, maxi=40)
                yield from C.releve(P)
                yield from D.join(t)
            else:                                                        # chassé à l'horizontale : il retombe sur ses pieds
                yield from K(G, P, aerien(G), 3, reaction=dict(kind='envol', vx=15.0, vy=1.0, fin='pieds'), recup=2, vite=1.1)
                yield from C.retombe(G)

        def x_pingpong(G, P):                                            # projeté, cueilli en plein vol
            yield from pret(G, P)
            yield from K(G, P, fort(G), 3, reaction=dict(kind='envol', vx=16.0, vy=5.5, releve=False), vite=1.15)
            yield 3
            if G is X:                                                   # déjà de l'autre côté : renvoyé d'où il vient
                yield from C.teleport(G, derriere=P, ecart=38.0)
                yield from K(G, P, fort(G), 3, reaction=pieds(15.0, 5.0), glisse=9999.0, recup=2)
            else:                                                        # Erzo le rattrape en courant : poing plongeant
                yield from K(G, P, 'plongeon_poing_en_avant', 3, reaction=pieds(16.0, 4.4), recup=2)
                yield from C.retombe(G)

        def x_clash(G, P):                                               # poing contre poing ; G repart le premier
            yield from pret(G, P)
            if abs(G.x - P.x) < 120.0:
                t = D.go(C.recule(P, 46.0, dur=5))
                yield from C.recule(G, 46.0, dur=5)
                yield from D.join(t)
            yield from C.clash(G, P, fort(G), fort(P), pw=4, ralenti=None, recul=24.0)
            yield from K(G, P, vif(G), 2, reaction=fin_(), recup=2)

        def x_traverse(G, P):                                            # il le traverse (boule, charge), se retourne, frappe dans le dos
            yield from pret(G, P)
            if abs(G.x - P.x) < 84.0: yield from C.recule(G, 60.0, dur=5)
            yield from C.traverse(G, P, COUPS[G.char]['traverse'], pw=2, reaction=dict(kind='recul', dist=8, dur=4),
                                  vitesse=22.0, depasse=44.0, fps=30)
            if G.y > C.sol + 1.0 or G.air:
                G.y = C.sol; G.air = False
            garde(G); G.look(P)
            yield from K(G, P, fort(G), 3, reaction=fin_(), recup=2, vite=1.15)

        def x_dos(G, P):                                                 # il passe dans son dos (téléportation ; Erzo : en courant, 2,5D)
            yield from pret(G, P)
            if G is X:
                yield from Bq(G, P, vif(G))
                yield from C.teleport(G, derriere=P)
            else:
                yield from C.tourne(G, P, dur=8, rayon=34.0, devant=rnd.random() < 0.5)
            yield from K(G, P, fort(G), 3, reaction=fin_(), glisse=9999.0, recup=2)

        def x_saisie(G, P):                                              # poing attrapé, tour de manège, jeté
            yield from pret(P, G)
            garde(G)
            mv = vif(P)
            yield from C.frappe(P, G, mv, pw=1, res='block', recup=0, pousse=0.0, garde_v=SAISIE[G.char], vite=1.2)
            fige(P, mv); P.jit = 0.5
            C.son('garde', 0.6, at=G)
            yield 3
            P.jit = 0.0
            yield from C.balance(G, P, tours=1.5, dur=18, rayon=26.0, pose_profil=SAISIE[G.char],
                                 lache=dict(vx=17.0, vy=5.0, fin='pieds'))
            garde(G)

        def x_homing(G, P):                                              # homing attack : trois rebonds (le faux Evan seulement)
            yield from pret(G, P)
            yield from C.homing(G, P, n=3, pw=2, fin=pieds(14.0, 4.5))
            yield from C.retombe(G)

        def x_ciel(G, P):                                                # il disparaît, tombe du ciel, rebondit
            yield from pret(G, P)
            yield from C.teleport(G, au_dessus=P, ecart=62.0)
            C.plan('PR', P, G, cadre='corps', hc=6.0, roll=3.0, libre=True, note='il tombe du ciel')
            yield from C.frappe(G, P, COUPS[G.char]['smash'], pw=4, reaction=recul(44.0), recup=1, glisse=9999.0)
            C._crash(P.x, 0.5, cratere=False)
            C.auto(coupe=False)
            yield from C.saut(G, x=G.x - cote(G, P) * 46.0, h=22.0, dur=9)
            garde(G)

        def x_fauche(G, P):                                              # fauché, cueilli avant de retomber
            yield from pret(G, P)
            tg = G.char == 'tango'
            yield from C.frappe(G, P, 't_glissade' if tg else 'balayette_glissee', pw=2, recup=1, vite=1.2,
                                reaction=dict(kind='haut', hauteur=30.0, dx=2.0, montee=5, flotte=12))
            yield from K(G, P, 't_revers' if tg else 'coup_de_pied_haut', 3, reaction=pieds(15.0, 3.0), recup=2)
            yield from C.retombe(G)

        def x_brise(G, P):                                               # trois coups de plus en plus lourds : la garde cède
            yield from pret(G, P)
            garde(P)
            for i in range(3): yield from Bq(G, P, vif(G), pw=1 + i, pousse=5.0 + 3.0 * i)
            C.effet('etincelles', P.x, P.y + 20.0, 0.8, 'white', 90.0); C.son('craque', 0.6, at=P)
            C._libere(P); C._pose_touche(P, G); P.jit = 1.2
            yield 3
            P.jit = 0.0
            yield from K(G, P, fort(G), 4, reaction=pieds(17.0, 5.0), glisse=9999.0, recup=2, vite=1.0)

        def x_spin(G, P):                                                # spin dash : il charge sur place, part en boule, retombe en piqué
            yield from pret(G, P)
            if abs(P.x - G.x) < 90.0: yield from C.recule(G, 70.0, dur=5)
            C._libere(G); G.look(P); G.play('spin_dash_charge', fps=30, loop='loop')
            C.son('charge', 0.5, at=G)
            for i in range(8):
                if i % 2 == 0: poussiere(G.x - G.face * 8, 0.4, sens=-G.face)
                yield 1
            yield from C.traverse(G, P, 'ball', pw=2, reaction=dict(kind='recul', dist=10, dur=4), vitesse=24.0, depasse=40.0, fps=30)
            yield from C.saut(G, x=P.x - cote(G, P) * 18.0, y=P.y + 50.0, h=10.0, dur=7, boule=True, atterrit=False)
            yield from K(G, P, 'coup_en_pique', 3, reaction=recul(42.0), glisse=9999.0, recup=2)
            yield from C.retombe(G)

        def x_perdu(G, P):                                               # Erzo frappe là où il était ; le coup vient de derrière
            yield from pret(P, G)
            garde(G)
            if abs(P.x - G.x) > 70.0: yield from C._fonce(P, G, marge=30.0)
            mv = fort(P)
            t = D.go(C.frappe(P, G, mv, pw=2, res='whiff', glisse=9999.0, recup=4))
            yield max(1, pre(P, mv) - 2)
            yield from C.teleport(G, derriere=P)
            yield from K(G, P, fort(G), 3, reaction=fin_(), glisse=9999.0, recup=2)
            yield from D.join(t)

        def x_mepris(G, P):                                              # Tango : deux ou trois esquives sans effort, une pichenette
            yield from pret(P, G)
            garde(G)
            for i in range(rnd.choice((2, 3))):
                yield from C.evite(G, P, vif(P), facon=tour('mepris', ['cote', 'baisse', 'dos', 'arriere']), dist=30.0,
                                   pose=BAISSE['tango'], recup=1, vite=1.2, tenue=4)
            yield from K(G, P, 't_pointe', 3, reaction=recul(52.0), recup=2)

        # ---- ceux d'Erzo
        def x_seisme(G, P):                                              # les deux poings dans le sol : la cour se soulève
            yield from pret(G, P)
            if abs(P.x - G.x) > 110.0: yield from C._fonce(G, P, marge=60.0)
            s = cote(G, P)
            yield from C.saut(G, x=G.x + s * 14.0, h=30.0, dur=8, atterrit=False)
            G.air = False; G.y = C.sol
            G.play('reception_lourde_poings_au_sol', fps=18, loop='once')
            xs = G.x + s * 14.0
            C._crash(xs, 0.8, cratere=False)
            for i in range(1, 4):
                C.effet('debris', xs + s * 22.0 * i, C.sol + 2.0, 0.5, delay=2 * i); C.effet('poussiere', xs + s * 22.0 * i, C.sol, 0.7, delay=2 * i)
            decor2.degat(D, xs + s * 30.0, 'fissure', 50.0)
            yield 3
            if abs(P.x - G.x) < 130.0 and P.y < 6.0:
                C._libere(P); C._pose_touche(P, G)
                S.act(P, C._r_haut(P, s, hauteur=36.0, dx=5.0, montee=6, flotte=10))
            yield 5
            yield from K(G, P, 'coup_de_pied_avant', 3, reaction=pieds(15.0, 4.5), recup=2)
            yield from C.retombe(G)

        def x_pousse(G, P):                                              # bulldozer : poussé à travers la cour, puis l'uppercut de feu
            yield from pret(G, P)
            garde(P)
            yield from Bq(G, P, 'direct_rapide_b', pousse=0.0)
            yield from C.pousse_loin(G, P, dist=rnd.uniform(90.0, 130.0), vitesse=10.0)
            yield from K(G, P, 'uppercut_enflamme', 3, reaction=pieds(12.0, 6.0), glisse=9999.0, recup=2)

        def x_bond(G, P):                                                # bond explosif : l'uppercut décolle, le poing plongeant suit
            yield from pret(G, P)
            yield from C.frappe(G, P, 'bond_explosif_uppercut', pw=3, recup=1, vite=1.5,
                                reaction=dict(kind='haut', hauteur=70.0, dx=6.0, montee=7, flotte=30))
            yield from C.rejoint(G, P, dur=6)
            yield from K(G, P, 'plongeon_poing_en_avant', 3, reaction=dict(kind='envol', vx=15.0, vy=0.5, fin='pieds'), recup=2)
            yield from C.retombe(G)

        def x_cueille(G, P):                                             # homing attack : paré, paré… cueilli en plein vol
            yield from pret(P, G)
            garde(G)
            for i in range(2):
                d = cote(P, G)
                yield from C.saut(P, x=G.x - d * 46.0, y=G.y + 44.0, h=14.0, dur=7, boule=True, atterrit=False)
                yield from C.frappe(P, G, 'homing_attack', pw=2, res='block', vite=1.35, recup=1, glisse=9999.0, pousse=5.0)
            d = cote(P, G)
            t = D.go(C.saut(P, x=G.x - d * 30.0, y=G.y + 30.0, h=18.0, dur=8, boule=True, atterrit=False))
            yield max(1, 8 - pre(G, 'uppercut_enflamme'))
            yield from C.frappe(G, P, 'uppercut_enflamme', pw=4, reaction=pieds(16.0, 6.0), glisse=9999.0, recup=2)
            yield from D.join(t)

        def x_devine(G, P):                                              # il apparaît devant, derrière : Erzo a deviné (ruade sans se retourner)
            yield from pret(P, G)
            garde(G)
            yield from C.teleport(P, devant=G)
            yield 2
            yield from C.teleport(P, derriere=G)
            yield from C.frappe(G, P, 'ruade', pw=3, reaction=fin_(), glisse=9999.0, recup=2, vite=1.3)

        def x_dessus(G, P):                                              # il tombe du ciel : paré au-dessus de la tête, le sol craque, renvoyé
            yield from pret(P, G)
            garde(G)
            s = cote(P, G)
            yield from C.saut(P, x=G.x - s * 24.0, y=62.0, h=20.0, dur=9, atterrit=False)
            C.plan('PR', G, P, cadre='corps', hc=6.0, roll=3.0, libre=True, note='il tombe du ciel')
            mv = COUPS[P.char]['smash'] if P.char != 'evan2' else 'pietinement_pique'
            yield from C.frappe(P, G, mv, pw=4, res='block', recup=0, pousse=0.0, glisse=9999.0)
            C._crash(G.x, 0.7)
            C.auto(coupe=False)
            yield 2
            yield from C.frappe(G, P, 'uppercut_enflamme', pw=4, reaction=pieds(15.0, 6.5), glisse=9999.0, recup=2)

        def x_pave(G, P):                                                # un pavé de la cour dans la figure… et Erzo derrière
            yield from pret(G, P)
            if abs(P.x - G.x) < 90.0: yield from C.recule(G, 64.0, dur=5)
            s = cote(G, P)
            bl = C.bloc(G.x + s * 15.0, 7.0, 0.0, 12.0)
            C.effet('debris', bl['x'], 4.0, 0.5); C.son('craque', 0.7, at=bl['x'])
            mvp = 't_direct' if P.char == 'tango' else 'coup_de_poing_fort'
            G.look(P); G.play('coup_de_pied_avant', fps=16, loop='once')
            yield pre(G, 'coup_de_pied_avant', 16 / 12.0)
            C.son('coup3', 0.9, at=G, coup=3); C.effet('choc', bl['x'], 12.0, 0.6, 'fire', 0.0)
            kx = pre(P, mvp); n = max(kx + 1, 8)
            x0b, x1b = bl['x'], P.x - s * 20.0

            def vole():
                for i in range(1, n + 1):
                    u = i / n
                    C.bouge(bl, x=x0b + (x1b - x0b) * u, y=7.0 + 13.0 * u + 10.0 * 4 * u * (1 - u), rot=34.0 * i * s)
                    yield 1
                C.casse(bl, 0.9, sens=-s); R.coup(float(s), 0.0, 0.5)
            t = D.go(vole())
            yield n - kx
            C._libere(P); P.look(G); P.play(mvp, fps=S.move_def(P, mvp)['fps'], loop='once')      # il pulvérise le pavé…
            yield from D.join(t)
            yield from K(G, P, 'grand_direct', 3, reaction=fin_(), recup=2)                        # … Erzo est derrière

        def change_cote(G, P):
            """G passe de l'autre côté de P avant d'attaquer (ramène le combat vers le milieu de la cour) ; jamais deux fois pareil"""
            yield from pret(G)
            v = tour((G is X, 'cote'), ['tp', 'saut', 'tp', 'derriere'] if G is X else ['derriere', 'devant'])
            if v == 'tp': yield from C.teleport(G, derriere=P)
            elif v == 'saut': yield from C.saut(G, x=P.x + cote(G, P) * 40.0, h=40.0, dur=9, boule=(G.char == 'evan2'))
            else:
                if abs(G.x - P.x) > 90.0: yield from C._fonce(G, P, marge=30.0)
                yield from C.tourne(G, P, dur=8, rayon=36.0, devant=(v == 'devant'))
            garde(G); G.look(P)

        TYPES = [
            dict(nom='serie', fn=x_serie, n=48, w=1.3), dict(nom='pare', fn=x_pare, n=52), dict(nom='evite', fn=x_evite, n=50),
            dict(nom='croise', fn=x_croise, n=54), dict(nom='rafale', fn=x_rafale, n=60), dict(nom='lance', fn=x_lance, n=100),
            dict(nom='pingpong', fn=x_pingpong, n=56), dict(nom='clash', fn=x_clash, n=62),
            dict(nom='traverse', fn=x_traverse, n=58, retourne=True), dict(nom='dos', fn=x_dos, n=56, retourne=True),
            dict(nom='saisie', fn=x_saisie, n=64, g=('erzo', 'tango')), dict(nom='homing', fn=x_homing, n=52, g=('evan2',)),
            dict(nom='ciel', fn=x_ciel, n=40, g=('evan2', 'tango')), dict(nom='fauche', fn=x_fauche, n=42, g=('evan2', 'tango')),
            dict(nom='brise', fn=x_brise, n=56), dict(nom='spin', fn=x_spin, n=66, g=('evan2',)),
            dict(nom='perdu', fn=x_perdu, n=46, g=('evan2', 'tango'), retourne=True), dict(nom='mepris', fn=x_mepris, n=74, g=('tango',)),
            dict(nom='seisme', fn=x_seisme, n=58, g=('erzo',)), dict(nom='pousse', fn=x_pousse, n=54, g=('erzo',)),
            dict(nom='bond', fn=x_bond, n=64, g=('erzo',)), dict(nom='cueille', fn=x_cueille, n=54, g=('erzo',), p=('evan2',)),
            dict(nom='devine', fn=x_devine, n=56, g=('erzo',), retourne=True), dict(nom='dessus', fn=x_dessus, n=48, g=('erzo',)),
            dict(nom='pave', fn=x_pave, n=52, g=('erzo',), maxi=2),
        ]

        def libre(m, dom, types=None, marge=6):
            """ÉCHANGES LIBRES jusqu'à l'instant m de la musique : jamais deux fois de suite le même, jamais d'attente.
            dom = part des échanges gagnés par Tango (0..1), ou fonction du temps de la musique."""
            while True:
                r = reste(m) - marge
                if r < 30: break
                p = dom(mt()) if callable(dom) else dom
                G, P = (X, E) if rnd.random() < p else (E, X)
                choix = None
                for (g, pp) in ((G, P), (P, G)):
                    for recents in (6, 3, 1, 0):
                        cands = [t for t in TYPES if (types is None or t['nom'] in types) and t['n'] <= r
                                 and ('g' not in t or g.char in t['g']) and ('p' not in t or pp.char in t['p'])
                                 and (recents == 0 or t['nom'] not in st['dern'][-recents:])
                                 and st['uses'].get(t['nom'], 0) < t.get('maxi', 6)]
                        if cands: break
                    if cands:
                        choix = (g, pp, rnd.choices(cands, weights=[t.get('w', 1.0) for t in cands])[0]); break
                    if callable(dom) or 0.0 < p < 1.0: continue          # sinon l'autre ne doit pas gagner ici
                    break
                if choix is None: break
                G, P, t = choix
                st['k'] += 1
                C.auto(coupe=(st['k'] % 3 == 0))
                f0 = D.f
                if abs(P.x) > 250.0 and abs(G.x) < abs(P.x) and G.x * P.x > 0:      # il le pousserait vers le bord : il change de côté
                    yield from change_cote(G, P)
                yield from t['fn'](G, P)
                n = D.f - f0
                st['dern'].append(t['nom']); st['uses'][t['nom']] = st['uses'].get(t['nom'], 0) + 1
                st['dur'][t['nom']] = max(st['dur'].get(t['nom'], 0), n)
                st['log'].append(('%-9s %s' % (t['nom'], G.char), round((f0 - F0) / FPS, 2), n, t['n']))
                if n > t['n']: print('  !! %s a duré %d images (prévu %d)' % (t['nom'], n, t['n']))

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

        # =========================================================================================== 1. intro (0 – 8 s)
        C.auto()
        yield from jq(0.7)
        # 9 : il fonce ; Erzo passe sous le premier coup, pare le deuxième et lui rend le troisième
        yield from C.evite(E, X, 'coup_de_poing', facon='baisse', pose=BAISSE['erzo'], tenue=4)
        garde(E)
        yield from Bq(X, E, 'coup_de_pied', pousse=5.0)
        yield from C.renvoi(E, X, 'coup_de_poing_2', 'grand_direct_b', pw=3, reaction=pieds(13.0, 4.2))
        yield 5
        yield from C.teleport(X, derriere=E)                            # projeté… il disparaît en plein vol : déjà derrière
        yield from K(X, E, 'coup_de_pied_arriere', 3, reaction=recul(46.0), glisse=9999.0, recup=2)
        yield from C.recule(X, 34.0, dur=6)
        X.look(E)                                                       # 10 : il souffle sur ses doigts
        C.plan('GP', X, dx=0.08 * X.face, pousse=0.06, note='il souffle sur ses doigts')
        X.play('souffle_sur_doigts', fps=15, loop='once')
        yield 24
        garde(E); E.look(X)
        C.plan('GP', E, dx=-0.08 * E.face, note='Erzo')
        mus(-4.0)
        yield from F.L(11, acteur=E, geste='poings_entrechoques', pos='bas', pause=1)      # « Allez, viens ! »
        mus(0.0)
        garde(E, X); face(E, X)
        D.mark('couplet1')

        # =========================================================================================== 2. couplet 1 (8 – 67 s)
        # 12 : le faux Evan multiplie les attaques, trop vite ; Erzo encaisse, se rétablit… et le lit de mieux en mieux
        yield from libre(67.6, lambda t: 0.95 - 0.37 * min(1.0, max(0.0, (t - 10.0) / 54.0)))
        D.mark('fin_couplet1')

        # =========================================================================================== 3. la suite d'Evan (67 – 69,8 s)
        yield from replace(-62.0, 46.0, dur=8)
        C.plan('PM', E, X, note='il prend du champ : la suite d\'Evan')
        yield from jq(68.0)
        yield from C.saut(X, h=13.0, dur=9)                             # 13 : petit saut
        garde(X)
        C.plan('TGP', (X.x, 4.0, 0.0), cadre='corps', dur=9, note='son pied')      # 14 : Erzo reconnaît le mouvement du pied
        poussiere(X.x + 4 * X.face, 0.3)
        yield 9
        C.plan('TGP', E, cadre='tete', dur=9, dx=-0.06 * E.face, note='Erzo l\'a vu')
        yield 4
        E.pose('arme_le_poing')                                         # il arme son poing AVANT que l'autre démarre
        yield 5
        C.plan('PM', E, X, hc=10.0, pousse=0.06, note='le direct')
        kx = pre(X, 'coup_de_poing_fort'); ke = pre(E, 'grand_direct')
        yield from jq(69.8, ke + 8 + kx + 5)
        # accélération + direct au visage : il arrive sur Erzo, qui n'a pas bougé d'un pouce
        yield from C._fonce(X, E, marge=44.0)
        yield from C.frappe(X, E, 'coup_de_poing_fort', pw=3, res='block', glisse=9999.0, pousse=0.0, recup=0, garde_v='arme_le_poing')
        fige(X, 'coup_de_poing_fort')                                   # 15 : il absorbe, les deux pieds au sol
        poussiere(E.x - 6 * E.face, 0.5, sens=-E.face)
        C.plan('PR', E, X, cadre='corps', roll=-3.0, pousse=0.08, note='il absorbe')
        yield from a_temps(69.8, E, X, 'grand_direct', pw=5, reaction='aucune', recup=5, plan=None)      # … et renvoie tout dans le ventre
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
        C.prof = 0.0

        # =========================================================================================== 4. pré-refrain 1 (70 – 79 s)
        C.plan('PR', E, hc=8.0, dx=0.13, pousse=0.05, note='Erzo, les deux pieds au sol')      # 17
        garde(E); E.face = -1
        yield 14
        # il jaillit des gravats en boule, du fond de la cour (2,5D)
        C.plan('PM', (MUR[0], 14.0, 508.0), cadre='corps', pousse=0.06, note='les gravats bougent')
        C._libere(X); X.air = False; X.y = C.sol; X.face = 1; X.rot = 0.0
        X.play('spin_dash_charge', fps=30, loop='loop')
        C.son('charge', 0.5, at=X)
        for i in range(10):
            if i % 3 == 0: poussiere(X.x - 8.0, 0.7, d=508.0)
            yield 1
        C.plan('PD', E, X, cadre='corps', w=12.0, note='la boule traverse la cour')
        C._joue(X, 'ball', fps=30, loop='loop', air=True)
        X.trail_n = 6; X.trail_alpha = 0.5; X.trail_step = 1
        C.son('dash', 0.9, at=X); C.effet('vent', 0, 0, 0.7, 'white', 0.0, dur=10)
        s = cote(X, E)
        E.look(X)
        yield from C.glisse(X, dx=(E.x - s * 15.0) - X.x, dd=-508.0, dur=10, courbe='in')
        X.trail_n = 0
        hx = E.x - s * 8.0                                              # Erzo la reçoit sur sa garde : il recule, les pieds plantés
        C._libere(E); E.look(X); C._pose(E, 'guard')
        C.effet('etincelles', hx, 20.0, 0.8, 'white', 180.0 if s > 0 else 0.0); C.effet('choc', hx, 20.0, 0.8, 'blue', 0.0)
        C.son('garde', 0.9, at=hx); C.son('coup3', 0.7, at=hx, coup=3); R.coup(float(s), 0.0, 0.7)
        S.act(E, C._r_recul(E, s, 52.0, 12, poussiere=True))
        C.auto(coupe=False)
        yield from C.saut(X, x=X.x - s * 44.0, h=44.0, dur=13, boule=True)      # la boule rebondit haut et retombe
        garde(X); X.look(E)
        yield from libre(75.9, 0.5)
        # 18 : rafale sur sa garde, coup de pied haut… jambe attrapée
        yield from pret(X, E)
        garde(E)
        yield from comble(77.5, X, E, av=pre(X, 'coup_de_pied_haut') + 12)
        yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, res='block', recup=0, pousse=0.0, garde_v=SAISIE['erzo'])
        fige(X, 'coup_de_pied_haut')
        C.plan('PR', E, X, cadre='corps', roll=3.0, pousse=0.06, note='il tient sa jambe')
        X.jit = 0.5; C.son('garde', 0.6, at=E)
        yield from jq(77.5)
        # … il le fait tourner autour de lui, de plus en plus vite, et le lâche sur le premier temps du refrain
        X.jit = 0.0
        C.plan('PM', E, cadre='corps', hc=24.0, w=12.0, note='il le fait tourner')
        yield from C.balance(E, X, tours=2.5, dur=max(20, reste(79.0)), rayon=27.0, pose_profil=SAISIE['erzo'],
                             lache=dict(vx=17.0, vy=7.0, releve=False))
        D.mark('refrain1')

        # =========================================================================================== 5. refrain 1 (79 – 108,4 s)
        # 20 : Erzo mène. Il le rattrape en plein vol, et ne le lâche plus.
        C.auto()
        yield 7
        yield from K(E, X, 'plongeon_poing_en_avant', 3, reaction=pieds(15.0, 5.0), recup=2)
        yield from C.retombe(E)
        yield from libre(104.0, 0.16)
        yield from comble(104.49, E, X, av=pre(E, 'uppercut_tournoyant'))
        # uppercut : Tango projeté vers le ciel ; Erzo bondit, le martèle et le ramène au sol
        yield from a_temps(104.49, E, X, 'uppercut_tournoyant', pw=4, recup=2, reaction=dict(kind='haut', hauteur=150.0, flotte=140))
        yield from C.rejoint(E, X)
        D.mark('ciel')
        k = 0
        while reste(107.72) > 24:
            yield from C.frappe(E, X, aerien(E), pw=1 + (k % 2), vite=1.25, recup=1, reaction=dict(kind='flotte', dx=6.0, dy=4.0, tenue=90))
            k += 1
            yield 2
        yield from a_temps(107.72, E, X, 'grand_direct', pw=3, recup=2, reaction=dict(kind='flotte', dx=8.0, dy=5.0, tenue=90))
        yield from jq(108.26, pre(E, 'e_pique'))
        yield from C.smash(E, X, 'e_pique', pw=5, ralenti=None, angle=66.0, releve=False, rebond=False)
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
        yield 7
        C.auto()
        # il frappe n'importe comment : tout lui revient
        yield from libre(122.4, 0.2, types=('pare', 'evite', 'saisie', 'cueille', 'devine', 'clash', 'croise', 'dessus', 'brise',
                                            'perdu', 'serie', 'pousse'))
        yield from comble(123.0, E, X, av=pre(E, 'grand_direct'))
        yield from a_temps(123.0, E, X, 'grand_direct', pw=4, reaction='aucune', recup=6, plan=None)       # en plein visage
        D.mark('visage')
        # 24 : le déguisement se fissure, un œil vert
        tk = sprites.sheet('tango'); ek = sprites.sheet('evan2')

        def montre(cle, nom, k=0):
            X.char = cle; X.sh = tk if cle == 'tango' else ek; X.mid = X.sh.stand_h * 0.48
            X.skin = None if cle == 'tango' else 'faux_evan'
            X.pose(nom, k)

        def fissure(n, a, b, pas=0.0):
            s = cote(E, X)
            for i in range(n):
                montre('tango', 'touche', 0)
                C.effet('eclair', X.x, X.y + 24.0, 0.5, 'green', 0.0); C.son('eclair', 0.45, at=X)
                X.x += s * pas
                yield a
                montre('evan2', 'touche_leger', 1)
                X.x += s * pas
                yield b
        C.plan('GP', X, dx=0.05, pousse=0.08, roll=-4.0, note='le déguisement se fissure')
        yield from fissure(3, 2, 5)
        montre('evan2', 'blesse_debout')

        # =========================================================================================== 8. transition (124 – 134 s)
        # 25 : Erzo ne lui laisse pas le temps : chaque coup fait sauter un peu plus le déguisement…
        C.auto()
        for (m, mv) in ((124.7, 'direct_rapide_b'), (125.6, 'coup_de_pied_avant'), (126.5, 'grand_direct_b')):
            yield from comble(m, E, X, av=pre(E, mv))
            yield from a_temps(m, E, X, mv, pw=3, reaction='aucune', recup=2)
            yield from fissure(2, 2, 3, pas=3.0)
            montre('evan2', 'blesse_debout')
        # … le quatrième, Tango l'arrête de la paume
        ke = pre(E, 'grand_direct')
        yield from comble(127.6, E, X, av=ke + 2)
        yield from jq(127.6, ke + 1)
        C.devient(X, 'tango', **REG_T); X.skin = None                    # Tango, lui-même
        X.look(E)
        D.flash(4, color=(120, 255, 140), alpha=0.7)
        yield 1
        yield from C.frappe(E, X, 'grand_direct', pw=4, res='block', glisse=9999.0, pousse=0.0, recup=0, garde_v='paume_stop', plan=None)
        fige(E, 'grand_direct')
        D.mark('tango')
        C.effet('onde', X.x, X.y + 18.0, 1.1, 'green', 0.0); C.effet('onde', X.x, C.sol, 1.0, sol=True)
        C.effet('debris', X.x, X.y + 18.0, 0.8, pal='cristal'); C.son('explosion1', 0.8, at=X); C.son('onde', 0.7, at=X)
        R.coup(0.0, 0.5, 0.9); decor2.choc(D, X.x, 0.0, 0.8)
        C.plan('PR', E, X, cadre='corps', roll=-4.0, pousse=0.08, note='il arrête son poing de la paume')
        E.jit = 0.5
        yield 15
        E.jit = 0.0
        C.auto(coupe=False)                                              # une poussée de la paume : Erzo traverse la cour en dérapant
        yield from C.frappe(X, E, 't_paume', pw=4, reaction=dict(kind='recul', dist=84.0, dur=15, poussiere=True), glisse=9999.0, recup=2)
        X.pose('tete_baissee_regard_noir')
        C.plan(27.0, X, cadre='tete', dx=0.06 * X.face, pousse=0.05, note='Tango')
        mus(-4.0)
        yield from F.L(26, acteur=X, pause=1, pos='bas')                # « C'est bon, j'ai compris. »
        mus(0.0)
        C.auto()
        # Erzo repart à l'assaut : Tango esquive tout, sans effort
        yield from libre(133.5, 1.0, types=('mepris', 'perdu', 'evite', 'dos', 'saisie'))
        yield from comble(134.0, X, E, av=pre(X, 't_glissade'))

        # =========================================================================================== 9. couplet 2 (134 – 158 s)
        # 27 : il vise les jambes ; Erzo perd l'équilibre ; frappé en plein vol, propulsé contre le mur
        yield from a_temps(134.0, X, E, 't_glissade', pw=2, reaction='aucune', recup=2)
        D.mark('balayage')
        C._libere(E); E.air = True; E.pose('vacille_bras_ecartes_a', 1)
        yield from C.glisse(E, dx=5.0 * cote(X, E), dy=17.0, dur=6, courbe='out3')
        yield from C.frappe(X, E, 't_paume', pw=4, reaction='aucune', recup=3)
        C.plan('PD', E, cadre='corps', w=14.0, note='Erzo vers le mur')
        WX, WY = -218.0, 96.0
        E.face = 1
        yield from C.vol(E, WX, WY, d=545.0, dur=20, arc=22.0, rot=-12.0, pose='hurt')
        C.choc_decor(WX, WY + 16.0, d=556.0, force=1.0, mur=True)
        C.plan('PL', (WX, WY - 6.0, 556.0), cadre='corps', roll=-4.0, note='le mur')
        yield 5
        yield from C.vol(E, WX, 0.0, d=508.0, dur=10, courbe='in', trainee=False, pose='hurt')
        C.prof = 508.0
        poussiere(WX, 1.0, d=508.0); C.son('chute', 0.8, at=WX)
        E.air = False; E.pose('tombe_assis_sonne', 4)
        C.prof = 0.0
        yield from C.retombe(X)
        garde(X); X.face = -1
        X.pose('t_nargue')                                              # il agite le doigt
        C.plan(27.0, X, cadre='tete', dx=0.06 * X.face, pousse=0.04, note='Tango')
        mus(-4.0)
        n28 = F.bg(28, acteur=X, pos='bas')                             # « T'as besoin d'avoir les pieds au sol, hein ? »
        yield 22
        # la réplique continue : Erzo est déjà debout et revient en courant du fond de la cour
        C.plan('PM', E, cadre='corps', w=8.0, note='Erzo revient')
        C.prof = 508.0
        yield from C.releve(E)
        C.prof = 0.0
        E.face = 1; E.play('sprint', fps=22, loop='loop')
        yield from C.glisse(E, dx=(X.x - 70.0) - E.x, dd=-508.0, dur=max(20, n28 - 22 - 12), courbe='io', poussiere=True)
        mus(0.0)
        garde(E, X); face(E, X)
        C.auto()
        yield from libre(143.4, 0.88)
        # 29 : le sol explose sous Erzo : envoyé plus haut que les toits
        yield from pret(X, E)
        yield from eruption(X, E, 132.0, flotte=130)
        D.mark('en_l_air')
        # 30 : poursuite dans les airs, d'un bâtiment à l'autre (impacts sur les accents)
        vols = [(147.63, 't_revers', (250.0, 200.0, 330.0), 12.0), (150.14, 't_paume', (-230.0, 150.0, 430.0), -12.0),
                (152.65, 't_direct', (40.0, 250.0, 250.0), 12.0)]
        k = 0
        for (m, mv, (vx, vy, vd), ro) in vols:
            while reste(m) > 26 + pre(X, mv):
                yield from C.frappe(X, E, aerien(X), pw=1 + (k % 2), vite=1.25, recup=1, reaction=dict(kind='flotte', dx=5.0, dy=3.0, tenue=90))
                k += 1
                yield 2
            yield from a_temps(m, X, E, mv, pw=4, reaction='aucune', recup=2)
            C.plan('PD', E, cadre='corps', w=13.0, libre=True, note='projeté dans les airs')
            E.face = 1 if vx < E.x else -1
            t = D.go(C.vol(E, vx, vy, d=vd, dur=13, arc=14.0, rot=ro, pose='hurt'))
            yield 5
            # Tango le rattrape (vitesse : rémanence), déjà là quand Erzo arrive
            C._libere(X); X.air = True; X.pose('t_vol'); X.trail_n = 5; X.trail_alpha = 0.5; X.trail_step = 1
            C.son('dash', 0.6, at=X)
            sx = 1 if vx > X.x else -1
            X.face = sx
            yield from C.glisse(X, dx=(vx + sx * 30.0) - X.x, dy=(vy + 4.0) - X.y, dd=vd - X.d, dur=8, courbe='io')
            X.trail_n = 0; X.look(E)
            yield from D.join(t)
            C.prof = vd
        # dernier coup : vers l'école ; Erzo plante ses gants dans l'angle du corps central (brique)
        yield from a_temps(154.6, X, E, 't_revers', pw=4, reaction='aucune', recup=2)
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
        yield 18
        # Tango, en l'air, le regarde
        C._libere(X); X.air = True
        X.x, X.y, X.d = -330.0, 276.0, 470.0; X.face = 1; X.pose('levitation_bras_ecartes')
        C.plan('PM', X, cadre='corps', hc=260.0, pousse=0.04, note='Tango, en l\'air')

        # =========================================================================================== 10. pré-refrain 2 (158 – 166 s)
        def assaut(m, grimpe=28.0, recul_=(-300.0, 40.0, 470.0), dur=14):
            """Tango fond sur le mur : son poing percute la brique à l'instant m ; Erzo vient de grimper"""
            yield from jq(m, dur)
            C.plan('PD', E, X, cadre='corps', note='assaut sur le mur')
            C._libere(X); X.air = True; X.face = 1; X.pose('t_vol'); X.trail_n = 4; X.trail_alpha = 0.45; X.trail_step = 1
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
            if recul_:                                                   # il se dégage, reprend du champ
                X.pose('levitation_bras_ecartes')
                yield from C.glisse(X, dx=recul_[0] - X.x, dy=(ye + recul_[1]) - X.y, dd=recul_[2] - X.d, dur=12, courbe='out3', arc=8.0)

        yield from assaut(158.01)
        yield from assaut(159.8, recul_=(-420.0, 96.0, 400.0))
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
        C._libere(X); X.air = True; X.face = 1; X.pose('t_vol'); X.trail_n = 6; X.trail_alpha = 0.5; X.trail_step = 1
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
        yield from a_temps(165.0, E, X, 'uppercut_enflamme', pw=5, reaction='aucune', recup=3, plan=None)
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
        yield 14
        # 33 : ils retombent dans la cour
        C.plan('PD', E, cadre='corps', w=12.0, note='ils retombent dans la cour')
        X.visible = True; X.x, X.y, X.d = 20.0, 330.0, 540.0
        t = D.go(C.vol(X, 30.0, 0.0, d=0.0, dur=24, arc=20.0, rot=10.0, courbe='in'))
        E.play('chute', fps=10, loop='loop')
        yield from C.vol(E, -52.0, 0.0, d=0.0, dur=22, arc=26.0, pose=None, courbe='in', trainee=False)
        C.prof = 0.0
        E.air = False; E.y = C.sol; E.play('reception_lourde_poings_au_sol', fps=16, loop='once')
        C._crash(E.x, 0.6, cratere=False)
        yield from D.join(t)
        C._crash(X.x, 0.8); X.air = False; C._pose(X, 'down')
        mus(0.0)
        yield 5
        yield from C.releve(X)
        garde(E, X); face(E, X)
        C.auto()
        D.mark('refrain2')
        # 34 : longue série au corps à corps ; Erzo l'empêche de reprendre de la distance, Tango attaque par les côtés
        yield from libre(180.5, 0.5, types=('rafale', 'pare', 'dos', 'serie', 'brise', 'saisie', 'clash', 'evite', 'fauche', 'mepris',
                                            'devine', 'pousse', 'seisme', 'perdu', 'croise'))
        # 35 : poing attrapé, direct à bout portant : Tango au sol ; Erzo bondit pour finir
        yield from comble(180.85, X, E)
        garde(E)
        yield from C.frappe(X, E, 't_direct', pw=2, res='block', recup=0, pousse=0.0, garde_v=SAISIE['erzo'])
        fige(X, 't_direct'); X.jit = 0.5; C.son('garde', 0.6, at=E)
        C.plan('PR', E, X, cadre='corps', roll=4.0, note='poing attrapé')
        yield 5
        X.jit = 0.0
        D.mark('attrape')
        yield from C.frappe(E, X, 'grand_direct', pw=4, reaction=dict(kind='sol', glisse=30.0, releve=False), glisse=9999.0, recup=2, plan=None)
        sx = cote(E, X)
        C.plan('PM', E, X, hc=8.0, note='il bondit pour finir')
        yield 6
        C._libere(E); E.air = True; E.look(X); E.play('bond_poing_leve', fps=12, loop='once')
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
        X.pose('t_saisit')
        C.plan('PR', E, X, cadre='corps', roll=-4.0, note='il lui attrape le bras')
        yield 3
        X.trail_n = 0
        yield from C.glisse(X, dx=(E.x - 21.0) - X.x, dur=5)
        E.jit = 0.5; C.son('garde', 0.7, at=E)
        E.look(X)
        yield from jq(184.25, pre(X, 't_direct'))
        yield from C.frappe(X, E, 't_direct', pw=4, reaction='aucune', recup=2, glisse=9999.0, plan=None)
        E.jit = 0.0; E.pose('douleur_encaisse')
        D.mark('ventre')
        C.plan('PM', E, X, cadre='corps', hc=6.0, note='il l\'écrase')
        yield from a_temps(COUPE, X, E, 't_marteau', pw=5, reaction='aucune', recup=6, plan=None)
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
    print('  [s29] temps musique : ' + '\n      '.join('%s=%.2f' % (k, (v - F0) / FPS) for k, v in sorted(D.marks.items(), key=lambda kv: kv[1])
                                              if not k.startswith('contact_') and not k.startswith('clash_')))
    for l in st['log']: print('   ', l)
    print('  [s29] échanges : %d ; par type : %s' % (sum(st['uses'].values()), ' '.join('%s×%d(%d)' % (k, v, st['dur'].get(k, 0))
                                                                                         for k, v in sorted(st['uses'].items()))))
    return D


if __name__ == '__main__':
    film3.run(build, 's29', workers=4)
