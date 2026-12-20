"""Scène 29 — GO ERZO ! Erzo contre Tango (déguisé en Evan, puis lui-même) sur « The Reason Gods Can Die ».
VERSION 4 : SYSTÈME DE COMBAT REFAIT (le brouillon v3 a été refusé : « Recule la caméra… on comprend rien… le deuxième film
était meilleur… tu prends même pas les bons sprites pour faire des combos… reprends vraiment le truc Metallix »).
  * CAMÉRA LARGE (combat3.Combat4) : plan à deux continu comme dans le film 2, les deux combattants toujours à l'image,
    aucun insert automatique ; plans rapprochés seulement pour les répliques et deux ou trois moments d'histoire.
  * VRAIS COUPS DES PLANCHES : chaque coup est une animation d'attaque complète du catalogue (Erzo, faux Evan).
  * TANGO : sa planche « après transfert » n'a NI coup de poing NI coup de pied. Il se bat donc avec ce qu'elle contient
    vraiment : paume (« repousse »), glissade dans les jambes (« dérape »), tirs d'énergie du doigt (« pointe du doigt »),
    boule levée à deux mains (« power-up bras levés »), lévitation, téléportation, blocages. Aucun coup inventé.
  * Chaque phrase du combat a une idée différente (aucune boucle, aucun tirage au sort) ; temps forts calés sur la musique.
Carte de la musique : assets/music/film3/reason_gods_can_die.sections.json ; moteur : engine/combat3.py (Combat4).
  python3 -I scenes3/s29_go_erzo.py build | png f1 f2 … | apercu <secondes> | (rien : rendu complet)"""
import os, sys, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film3, combat3, decor2, paths, sprites
from engine.director import FPS, ease

MP3 = 'assets/music/film3/reason_gods_can_die.mp3'
F0 = 285                 # image où la musique démarre (9,5 s : le face-à-face et les cris du poste de sécurité)
COUPE = 185.80           # la musique s'arrête net ici (fin du 2e refrain) : Erzo écrasé contre le béton
FIN = 6.4                # silence après la coupe (s)
DUREE = F0 / FPS + COUPE + FIN
CHX, CHD = 124.0, 512.0  # Chann, à terre au pied des marches de l'école (les débris de la façade tomberont sur elle)
MUR = (-92.0, 112.0)     # là où le faux Evan s'écrase dans la façade (x, y) ; les bancs sont sur sa trajectoire
X0V = -43.0              # d'où il part (x), à peu près : les bancs sont posés sur la ligne X0V -> MUR
MD = 546.0               # profondeur de la façade de l'école

BAISSE = ('accroupi_pret_a_bondir', 2)          # Erzo passe sous un coup
SAISIE = ('e_saisit', 1)                        # Erzo attrape (un poing, une jambe)
REG_E = dict(coups_sol=['direct_rapide_b', 'coup_de_pied_avant', 'grand_direct_b', 'direct_gauche', 'grand_direct'],
             coups_air=['plongeon_poing_en_avant', 'grand_direct', 'coup_de_pied_avant'], lanceur='uppercut_tournoyant',
             smash='e_pique', scheme='fire', vitesse=18.0, garde='neutre_garde_profil', touche=('touche', 0), projete='touche',
             a_terre=('tombe_assis_sonne', 4), se_releve='releve_erzo', course='sprint', saut='bond_poing_leve', chute='chute',
             atterrit='atterrit', derape=('derape', 2), essouffle='assis_epuise', boule='bond_poing_leve')
REG_X = dict(coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_pied_haut', 'coup_de_poing_fort'],
             coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'],
             lanceur='uppercut_pied_montant', smash='coup_en_pique', scheme='blue', vitesse=22.0, homing=True,
             garde=('garde_bloque', 2), touche=('touche_leger', 1), projete=('touche_lourd_assis', 1),
             a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court', course='sprint', saut='saute',
             chute='tombe_bras_ecartes', atterrit='atterrit', derape=('derape', 3), charge='charge_poings_serres',
             essouffle=('epuise_a_genoux', 2), boule='boule_roule')
# Tango : uniquement ce que montre sa planche (t_paume = « repousse » r6_7-8 ; t_glissade = « s'accroupit » + « dérape »)
REG_T = dict(coups_sol=['t_paume', 't_glissade'], coups_air=['t_paume'], lanceur='t_paume', smash='t_paume', scheme='green',
             vitesse=23.0, vole=True, garde=('garde', 0), touche=('touche', 0), projete='projete', a_terre=('a_terre', 0),
             se_releve='se_releve', course='t_dash', saut='saute', chute='t_chute', atterrit=('s_accroupit', 1),
             derape=('derape', 0), vol='t_vol', rayon=('pointe_du_doigt', 1))


# RYTHME. Chaque passage est une suite de PHRASES (une idée de combat chacune). Leur durée naturelle (DN, mesurée : la
# construction l'affiche) sert à répartir le peu de temps qui reste jusqu'au prochain rendez-vous avec la musique en brefs
# face-à-face ENTRE les phrases (jamais un long temps mort). S29_LIBRE=1 : rien n'attend (pour mesurer).
CALE = os.environ.get('S29_LIBRE') != '1'
# distance de départ voulue pour certaines phrases (les autres : 84, au contact) -- voir poursuit()
LOIN = {'b homing': 150.0, 'rebonds': 140.0, 'duel de charges': 230.0, 'anti-aérien': 150.0, 'h ils se croisent': 170.0,
        'c2 la boule attrapée': 150.0, 'le pavé': 170.0, 'boule folle': 150.0, 'c les tirs, la charge': 130.0}
SECTIONS = dict(
    c1=(67.57, ['a vitesse', 'b homing', 'rebonds', 'c par-dessus', 'la course', 'd ping-pong', 'le double', 'combo de poings',
                'e sa garde tient', 'la feinte', 'saute-mouton', 'f poing contre poing', 'la prise', 'g autour de lui', 'duel de charges',
                'anti-aérien', 'h ils se croisent', 'bond explosif']),
    r1=(103.29, ['b poings dans le sol', 'c dans son dos', 'c2 la boule attrapée', 'd bulldozer', 'le pavé', 'd2 le marteau']),
    f1=(122.0, ['b paré, rendu', 'c le piqué', 'boule folle']),
    r2=(179.95, ['a2 il le rattrape', 'b trois coups qui portent', 'c les tirs, la charge', "d l'onde, tenue", 'e il est partout']))
DN = {'a vitesse': 2.03, 'b homing': 1.83, 'rebonds': 2.43, 'c par-dessus': 3.57, 'la course': 3.93,
      'd ping-pong': 4.23, 'le double': 1.13, 'combo de poings': 2.27, 'e sa garde tient': 2.80, 'la feinte': 2.77,
      'saute-mouton': 1.83, 'f poing contre poing': 4.83, 'la prise': 3.07, 'g autour de lui': 4.17,
      'duel de charges': 2.53, 'anti-aérien': 4.77, 'h ils se croisent': 2.57, 'bond explosif': 2.97,
      'b poings dans le sol': 2.70, 'c dans son dos': 2.90, 'c2 la boule attrapée': 4.40, 'd bulldozer': 3.33,
      'le pavé': 2.70, 'd2 le marteau': 2.97, 'b paré, rendu': 2.03, 'c le piqué': 2.63, 'boule folle': 2.67,
      'a2 il le rattrape': 1.87, 'b trois coups qui portent': 1.57, 'c les tirs, la charge': 3.33,
      "d l'onde, tenue": 0.80, 'e il est partout': 1.33}


class Point:
    """point mobile que la caméra peut suivre (un accessoire posé par C.bloc)"""
    name = 'point'; mid = 0.0

    def __init__(self, b):
        self.b = b; self.sh = type('S', (), dict(stand_h=0.0, hw=6.0))()
    x = property(lambda s: s.b['x']); y = property(lambda s: s.b['y']); d = property(lambda s: s.b['d'])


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
    st = dict(mus=[(0, 0.0)], log=[], dn=[], ph=None)

    def main():
        C = combat3.Combat4(D, S, E, X, bornes=(-540, 540), zmin=2.8)
        C.regle(E, **REG_E)
        C.regle(X, **REG_X)
        R = C.real

        # ------------------------------------------------------------------------------------------ petits outils
        def T(m): return F0 + int(round(m * FPS))

        def reste(m): return T(m) - D.f

        def jq(m, av=0):
            yield from C.jusqua(T(m) - int(av))

        def pre(A, mv, vite=1.0):
            m = S.move_def(A, mv)
            return max(1, int(round(m['contact'] * FPS / (m['fps'] * vite))))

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

        def cote(A, V): return 1 if V.x >= A.x else -1               # sens A -> V

        def fige(A, mv):
            """A reste sur l'image de contact de son coup (bras ou jambe tenu par l'autre)"""
            A.pose(mv, S.move_def(A, mv)['contact'])

        def poussiere(x, f=0.6, d=None, sens=0):
            C.effet('poussiere', x, C.sol, f, sens=sens, **({} if d is None else dict(d=d)))

        def envol(vx, vy=4.5, fin='pieds', **kw):
            """projection COURTE (les deux restent dans le cadre) : l'autre lui court après aussitôt (voir poursuit)"""
            return dict(kind='envol', vx=vx * 0.75, vy=vy, fin=fin, **kw)

        def recul(dist, dur=10): return dict(kind='recul', dist=dist, dur=dur, poussiere=dist >= 30)

        def haut(h, dx=6.0, montee=8, flotte=10): return dict(kind='haut', hauteur=h, dx=dx, montee=montee, flotte=flotte)

        def chaine(A, V, *coups, vite=1.2, pousse=7.0, fin=None, pw_fin=3, garde_v=None, **kw):
            """ENCHAÎNEMENT de vrais coups de la planche, sans pause : chaque coup est joué en entier jusqu'au contact et le
            suivant part aussitôt. Un nom terminé par « ! » est PARÉ par V (garde_v = sa pose de parade, ou une liste de poses
            qui tournent). Le dernier coup (pw_fin) finit par la réaction `fin`."""
            nb = 0
            for i, c in enumerate(coups):
                mv, bloc = (c[:-1], True) if c.endswith('!') else (c, False)
                g = None
                if bloc:
                    g = garde_v[nb % len(garde_v)] if isinstance(garde_v, list) else garde_v
                    nb += 1
                if i == len(coups) - 1:
                    if bloc: yield from C.frappe(A, V, mv, pw=pw_fin, res='block', pousse=pousse, recup=2, garde_v=g, **kw)
                    else: yield from C.frappe(A, V, mv, pw=pw_fin, reaction=fin, recup=3, **kw)
                else:
                    yield from C.frappe(A, V, mv, pw=1 if bloc else 2, res='block' if bloc else 'hit', vite=vite, recup=1,
                                        pousse=pousse, garde_v=g)

        def a_temps(m, A, V, mv, **kw):
            """le coup TOUCHE à l'instant m de la musique ; si A est loin, il court d'abord jusqu'à V"""
            k = pre(A, mv, kw.get('vite', 1.0))
            if (abs(V.x - A.x) > 64.0 or abs(V.y - A.y) > 40.0) and reste(m) - k > 2:
                C._libere(A); A.look(V)
                yield from C._fonce(A, V, S.move_def(A, mv), marge=34.0)
                A.look(V)
                if reste(m) - k > 2 and A.y <= C.sol + 1: C._pose(A, 'guard')
            yield from jq(m, k)
            st['log'].append('   @ %-22s visé %7.2f s -> %7.2f s' % (mv, m, (D.f + k - F0) / FPS))
            yield from C.frappe(A, V, mv, glisse=9999.0, **kw)

        def replace(xe, xx, dur=9):
            """les deux regagnent en courant des positions données (remet le combat au milieu de la cour, sur le plan 0)"""
            yield from C.attendre(E, X, maxi=45)
            ts = []
            for a, x in ((E, xe), (X, xx)):
                C._libere(a); a.air = False; a.y = C.sol; a.rot = 0.0
                if abs(x - a.x) > 8 or abs(a.d) > 2:
                    if abs(x - a.x) > 8: a.face = 1 if x > a.x else -1
                    C._joue(a, 'run', fps=24, loop='loop', air=False)
                    C.son('dash', 0.4, at=a)
                    a.trail_n = 3; a.trail_alpha = 0.35; a.trail_step = 1
                    ts.append(D.go(C.glisse(a, dx=x - a.x, dd=-a.d, dur=dur, courbe='io', poussiere=True)))
            for t in ts: yield from D.join(t)
            for a in (E, X): a.trail_n = 0
            C.prof = 0.0
            garde(E, X); face(E, X)

        def au_sol(a): return a.y <= C.sol + 1 and abs(a.d) < 1

        def court_vers(a, o, e=84.0):
            """a COURT APRÈS o tant que o vole ou se relève, et s'arrête à e de lui, en garde"""
            C._libere(a); a.air = False; a.y = C.sol; a.rot = 0.0
            court = False
            k = 0
            while k < 110:
                s = 1.0 if o.x >= a.x else -1.0
                r = ((o.x - s * e) - a.x) * s
                if r <= (3.0 if court else 34.0):
                    if C.libre(o): break
                    if court:
                        court = False; a.trail_n = 0; a.look(o); C._pose(a, 'guard')
                else:
                    if not court:
                        court = True
                        C._joue(a, 'run', fps=26, loop='loop', air=False); C.son('dash', 0.45, at=a)
                        a.trail_n = 3; a.trail_alpha = 0.35; a.trail_step = 1
                        poussiere(a.x, 0.4, sens=-s)
                    a.face = int(s)
                    a.x = C._borne(a.x + s * min(r, max(6.0, min(14.0, r / 4.0))))
                    if k % 3 == 1: poussiere(a.x - s * 6.0, 0.25, sens=-s)
                k += 1
                yield 1
            a.trail_n = 0
            a.look(o); C._pose(a, 'guard')

        def poursuit(e=84.0):
            """PERSONNE N'ATTEND PLANTÉ : pendant que l'un vole ou se relève, l'autre lui court après et arrive quand il se
            remet debout ; s'ils sont tous deux debout mais loin (ou collés à un bord de la cour), ils se foncent dessus et
            se retrouvent à la distance e, vers le milieu."""
            for a in (E, X):                                             # un coup porté en l'air : celui qui ne vole pas RETOMBE
                if C.libre(a) and a.y > C.sol + 1 and abs(a.d) < 1 and not (a.c2.get('vole') and a.y > C.sol + 20):
                    if a.y <= C.sol + 8.0: a.y = C.sol; a.air = False
                    else: yield from C.retombe(a)
            for a, o in ((E, X), (X, E)):
                if C.libre(a) and not C.libre(o) and au_sol(a) and abs(o.d) < 1:
                    yield from court_vers(a, o, e)
                    break
            yield from C.attendre(E, X, maxi=110)
            if not (au_sol(E) and au_sol(X)):
                st['log'].append('   (pas de regroupement : E y %.0f d %.0f, X y %.0f d %.0f)' % (E.y, E.d, X.y, X.d))
                return
            dx = abs(X.x - E.x); c = (E.x + X.x) / 2.0
            if dx > e + 66.0 or max(abs(E.x), abs(X.x)) > 430.0:
                s = 1.0 if X.x >= E.x else -1.0
                ee = e if dx > e + 66.0 else max(56.0, dx)
                c = max(-290.0, min(290.0, c))
                xe, xx = c - s * ee / 2.0, c + s * ee / 2.0
                yield from replace(xe, xx, dur=max(6, min(14, int(max(abs(xe - E.x), abs(xx - X.x)) / 20.0))))

        def face_a_face(n):
            """bref face-à-face (2,5D) : ils se tournent autour d'un quart de tour sans se quitter des yeux, et reviennent"""
            C._libere(E); C._libere(X)
            cx = (E.x + X.x) / 2.0; r = max(24.0, abs(X.x - E.x) / 2.0); sE = -1.0 if E.x < X.x else 1.0
            st['cs'] = -st.get('cs', -1)
            for a in (E, X): a.rot = 0.0; a.air = False; a.y = C.sol
            E.play('marche_garde_3_4', fps=10, loop='loop'); C._pose(X, 'guard')
            for i in range(1, int(n) + 1):
                th = math.radians(26.0) * math.sin(math.pi * i / n) * st['cs']
                E.x = C._borne(cx + sE * r * math.cos(th)); X.x = C._borne(cx - sE * r * math.cos(th))
                E.d = max(0.0, sE * r * 0.8 * math.sin(th)); X.d = max(0.0, -sE * r * 0.8 * math.sin(th))
                E.look(X); X.look(E)
                yield 1
            E.d = X.d = 0.0
            garde(E, X)

        def ancre(nom, m=None):
            """DÉBUT D'UNE PHRASE. m donné : rendez-vous fixe avec la musique. Sinon la phrase appartient à une section
            (SECTIONS) : elle prend sa part du temps libre restant avant la fin de la section. Le temps d'attente devient un
            bref face-à-face qui bouge (2,5D), jamais deux persos plantés."""
            yield from poursuit(LOIN.get(nom, 84.0))
            if st.get('ph'):                                             # durée naturelle de la phrase précédente (journal),
                st['dn'].append((st['ph'][0], (D.f - st['ph'][1]) / FPS))    # poursuite comprise
            if m is None:
                fin, noms = next(v for v in SECTIONS.values() if nom in v[1])
                suite = noms[noms.index(nom):]
                r = int(max(0.0, (reste(fin) - sum(DN.get(n, 3.0) for n in suite) * FPS) / len(suite)))
                vise = (D.f + r - F0) / FPS
            else:
                r = reste(m); vise = m
            st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images   (E %4.0f  X %4.0f)'
                             % (nom, vise, (D.f - F0) / FPS, r, E.x, X.x))
            if r > 0 and CALE:
                f1 = D.f + r
                yield from C.attendre(E, X, maxi=r)
                r = f1 - D.f
                if (r >= 10 and E.y <= C.sol + 1 and X.y <= C.sol + 1 and abs(E.d) < 1 and abs(X.d) < 1
                        and 30.0 < abs(X.x - E.x) < 260.0):
                    yield from face_a_face(min(r, 30))
                yield from C.jusqua(f1)
            st['ph'] = (nom, D.f) if m is None else None

        # ------------------------------------------------------------------------------------------ outils de chorégraphie
        def val(v): return v() if callable(v) else v

        def prend(a, pose):
            if pose is not None: a.pose(*pose) if isinstance(pose, tuple) else a.pose(pose)

        def tp(x, y, pose=None, vide=1):
            """Tango disparaît et reparaît en (x, y), en l'air ou au sol, dans la pose donnée"""
            yield from C.teleport(X, x=max(-510.0, min(510.0, val(x))), y=max(C.sol, val(y)), vide=vide)
            X.d = E.d; X.air = X.y > C.sol + 1; X.rot = 0.0; X.look(E)
            prend(X, pose)

        def tp_esquive(mv, vite=1.1, pose=None, **ou):
            """Erzo frappe (vrai coup de sa planche) ; Tango DISPARAÎT juste avant le contact et reparaît ailleurs
            (ou = où : arguments de C.teleport ; x / y peuvent être des fonctions évaluées au dernier moment)"""
            m = S.move_def(E, mv)
            if abs(X.x - E.x) > 80.0 or abs(X.y - E.y) > 40.0:
                C._libere(E); E.look(X)
                yield from C._fonce(E, X, m, marge=40.0)
            k = pre(E, mv, vite)

            def fuit():
                yield max(0, k - 2)
                yield from C.teleport(X, vide=1, **{a: val(b) for a, b in ou.items()})
                X.air = X.y > C.sol + 1; X.rot = 0.0; X.look(E)
                prend(X, pose)
            t = D.go(fuit())
            yield from C.frappe(E, X, mv, pw=2, res='whiff', vite=vite, recup=1, glisse=9999.0)
            yield from D.join(t)

        def saut_vide(anim, pose=None, derive=None, **ou):
            """Erzo BONDIT sur Tango (qui flotte hors de portée) ; Tango disparaît (ou s'écarte en flottant : derive=(dx, dy)) :
            Erzo traverse le vide et retombe"""
            C._libere(E); E.look(X); E.air = True; E.rot = 0.0
            E.play(anim, fps=14, loop='once'); C.son('whoosh2', 0.6, at=E)
            poussiere(E.x, 0.4)
            x0 = E.x; tx, ty = X.x, max(40.0, X.y - 6.0)

            def fuit():
                yield 5
                if derive is not None:
                    prend(X, pose)
                    yield from C.glisse(X, dx=derive[0], dy=derive[1], dur=9, courbe='io')
                else:
                    yield from C.teleport(X, vide=1, **{a: val(b) for a, b in ou.items()})
                X.air = X.y > C.sol + 1; X.rot = 0.0; X.look(E)
                prend(X, pose)
            t = D.go(fuit())
            n = 15
            for i in range(1, n + 1):
                u = i / n
                E.x = x0 + (tx - x0) * min(1.0, u * 1.6); E.y = C.sol + ty * 4 * u * (1 - u)
                if i == 9: E.play('chute', fps=10, loop='loop')
                yield 1
            E.y = C.sol; E.air = False; E.play('atterrit', fps=16, loop='once')
            poussiere(E.x, 0.5); C.son('atterrit', 0.6, at=E)
            yield from D.join(t)
            yield 3
            garde(E); E.look(X)

        def seisme():
            """Erzo bondit et retombe LES DEUX POINGS DANS LE SOL : la cour se soulève sous l'autre, qui décolle"""
            if abs(X.x - E.x) > 150.0: yield from C._fonce(E, X, marge=120.0)
            C._libere(E); E.look(X); s = E.face
            E.air = True; E.play('bond_poing_leve', fps=14, loop='once'); C.son('whoosh2', 0.6, at=E)
            poussiere(E.x, 0.4)
            x0 = E.x; x1 = C._borne(X.x - s * 54.0)
            for i in range(1, 12):
                u = i / 11
                E.x = x0 + (x1 - x0) * u; E.y = C.sol + 4 * 46.0 * u * (1 - u)
                yield 1
            E.y = C.sol; E.air = False
            E.play('reception_lourde_poings_au_sol', fps=18, loop='once')
            C._crash(E.x + s * 8.0, 0.8, cratere=False)
            decor2.degat(D, E.x + s * 26.0, 'fissure', 46.0)
            for i in range(1, 4):                                       # l'onde court dans le sol jusqu'à lui
                C.effet('debris', E.x + s * 14.0 * i, C.sol + 3.0, 0.5); poussiere(E.x + s * 14.0 * i, 0.6, sens=s)
                yield 1
            if abs(X.x - E.x) < 110.0 and X.y <= C.sol + 4.0:
                C._libere(X); C._pose_touche(X, E); X.flash(1, 0.8)
                C.effet('onde', X.x, C.sol, 0.9, sol=True); C.effet('debris', X.x, C.sol + 3.0, 0.8)
                C.son('explosion1', 0.7, at=X); R.coup(0.0, 0.6, 0.7)
                S.act(X, C._r_haut(X, s, hauteur=64.0, dx=4.0, montee=7, flotte=7))
            yield 6
            garde(E); E.look(X)
            n = 0
            while n < 30 and not (n > 6 and X.y < 44.0):                # il le cueille à la retombée
                n += 1; yield 1

        def eruption(hauteur=132.0, tenue=130):
            """le tir de Tango frappe le sol SOUS Erzo : la cour explose et l'envoie plus haut que les toits"""
            t = D.go(C.tir(X, None, pw=4, pose=('pointe_vers_le_bas', 2), vers=(E.x, C.sol + 2.0), tenue=5))
            yield 2
            st['log'].append('   @ %-22s visé %7.2f s -> %7.2f s' % ('le sol explose', 143.4, (D.f - F0) / FPS))
            C.son('explosion1', 0.8, at=E); C.son('onde', 0.6, at=E)
            C.effet('explosion', E.x, C.sol + 6.0, 0.7, 'green', 90.0); C.effet('onde', E.x, C.sol, 0.9, sol=True)
            C.effet('debris', E.x, C.sol + 3.0, 0.8)
            decor2.degat(D, E.x, 'fissure', 40.0); R.coup(0.0, 0.6, 0.7)
            C._libere(E); C._pose_touche(E, X); E.flash(1, 0.8)
            S.act(E, C._r_haut(E, cote(X, E), hauteur=hauteur, dx=4.0, montee=7, flotte=tenue))
            yield from D.join(t)

        def jette(x, y, dur=12, arc=8.0, sg=1, courbe='out3'):
            """Erzo est projeté en l'air jusqu'à (x, y) (il ne vole pas : c'est le coup qui l'emporte)"""
            x = max(-500.0, min(500.0, val(x))); y = max(40.0, val(y))
            E.face = -int(sg)
            yield from C.vol(E, x, y, dur=dur, arc=arc, rot=10.0 * sg, pose='hurt', courbe=courbe)

        def flotte(a, dy, dur):
            """a dérive doucement en l'air (dy sur dur images) pendant que l'autre agit -> tâche (t.alive = False l'arrête)"""
            def g():
                y0 = a.y
                for i in range(1, int(dur) + 1):
                    a.y = max(C.sol, y0 + dy * i / dur); yield 1
            return D.go(g())

        def corps_lance(x, y):
            """Tango reparaît de l'autre côté et se lance DE TOUT SON CORPS à travers Erzo, qui repart vers (x, y)"""
            sg = 1 if val(x) > E.x else -1
            yield from tp(E.x - sg * 104.0, E.y + 4.0, 't_vol')
            X.face = sg; X.trail_n = 5; X.trail_alpha = 0.5; X.trail_step = 1
            C.son('dash', 0.8, at=X); C.effet('vent', 0, 0, 0.6, 'white', 0.0 if sg > 0 else 180.0, dur=8)
            yield 2
            x0, y0 = X.x, X.y
            for i in range(1, 6):
                u = i / 5.0
                X.x = x0 + (E.x - sg * 14.0 - x0) * u; X.y = y0 + (E.y - y0) * u
                yield 1
            C._libere(E); C._pose_touche(E, X)
            C._impact(X, E, E.x - sg * E.sh.hw * 0.4, E.y + E.mid, 3, 'green', sg)
            tj = D.go(jette(x, y, dur=13, arc=8.0, sg=sg))
            for i in range(1, 7):                                       # il finit sa course au-delà
                X.x = C._borne(X.x + sg * 13.0 * (1.0 - i / 7.0)); yield 1
            X.trail_n = 0; X.pose('levitation_bras_ecartes'); X.look(E)
            yield from D.join(tj)

        def boule(tx, ty, fin, vit=17.0, r=5.0):
            """une boule d'énergie de Tango vers (tx, ty) ; fin(x, y) à l'arrivée (le mur éclate, ou Erzo la brise du poing)"""
            ox, oy = C._bouche(X)
            C.son('tir', 0.7, at=X); C.effet('lueur', ox, oy, 0.4, 'green', 0.0, dur=4)
            e = C.effet('boule', ox, oy, 0.6, 'green', 0.0, rayon=r, dur=240)
            es = e if isinstance(e, list) else [e]
            x, y = ox, oy
            while True:
                dx, dy = tx - x, ty - y; dist = math.hypot(dx, dy)
                if dist <= vit: break
                x += dx / dist * vit; y += dy / dist * vit
                for q in es: D.fx_set(q, x=x, y=y)
                yield 1
            C.stop(es, 0)
            fin(tx, ty)

        def grosse_boule(nb, cible, dur):
            """Tango, bras levés : une boule grossit au-dessus de ses mains (nb images), il la lance ; elle percute Erzo et
            l'EMPORTE jusqu'au point `cible` = (x, y, d) de la façade en `dur` images, où elle explose"""
            bx, by = X.x, X.y + 46.0
            e = C.effet('boule', bx, by, 0.9, 'green', 0.0, rayon=3.0, dur=600)
            es = e if isinstance(e, list) else [e]
            au = C.aura(X, 'green', dur=nb + 8, niveau=1.2)
            for i in range(int(nb)):
                for q in es: D.fx_set(q, x=bx, y=by, r=3.0 + 13.0 * (i / max(1.0, nb - 1.0)) ** 0.7)
                if i % 7 == 3: C.effet('eclair', bx, by, 0.5, 'green', 0.0)
                yield 1
            X.look(E); X.pose('pointe_vers_le_bas', 2)                  # il l'abat
            C.son('tir', 0.9, at=X); C.son('whoosh3', 0.7, at=X); C.stop(au, 4)
            for i in range(1, 4):
                u = i / 3.0
                for q in es: D.fx_set(q, x=bx + (E.x - bx) * u, y=by + (E.y + 18.0 - by) * u)
                yield 1
            C._libere(E); C._pose_touche(E, X); E.flash(2, 0.8); E.rot = 0.0
            C.son('coup4', 0.9, at=E, coup=4); R.coup(-1.0, 0.2, 0.7)
            C.effet('choc', E.x, E.y + 18.0, 0.8, 'green', 0.0)
            cx, cy, cd = cible
            E.face = 1 if cx < E.x else -1                              # il regarde la boule qui le pousse
            C.plan(5.6, E, cadre='corps', w=10.0, coupe=False, note='la boule l\'emporte vers la façade')
            x0, y0, d0 = E.x, E.y, E.d
            E.trail_n = 3; E.trail_alpha = 0.3; E.trail_step = 2
            for i in range(1, int(dur) + 1):
                u = i / float(dur)
                E.x = x0 + (cx - x0) * u; E.y = y0 + (cy - y0) * u; E.d = d0 + (cd - d0) * u
                for q in es: D.fx_set(q, x=E.x + E.face * 15.0, y=E.y + 18.0, d=E.d)
                yield 1
            E.trail_n = 0
            C.stop(es, 0)
            st['log'].append('   @ %-22s visé %7.2f s -> %7.2f s' % ('boule sur la façade', 154.6, (D.f - F0) / FPS))
            C.choc_decor(cx - 4.0, cy + 2.0, d=556.0, force=1.0, mur=True)
            C.effet('explosion', cx + 8.0, cy, 0.5, 'green', 0.0, r=16.0, debris=0, d=cd)
            C.son('explosion2', 0.9, at=cx); D.flash(2, alpha=0.5, color=(150, 255, 170))

        # ------------------------------------------------------------------------------------------ phrases (une idée chacune)
        def p_rebonds():
            """spin dash paré ; la boule rebondit et retombe deux fois sur sa garde ; la troisième passe"""
            C._libere(X); X.look(E); X.play('spin_dash_charge', fps=30, loop='loop'); C.son('charge', 0.5, at=X)
            for i in range(8):
                if i % 3 == 0: poussiere(X.x - 8.0 * X.face, 0.6, sens=-X.face)
                yield 1
            yield from C.traverse(X, E, 'ball', pw=2, res='block', vitesse=22.0, depasse=-18.0, air=False)
            S.act(E, C._r_recul(E, cote(X, E), 18.0, 6, poussiere=True))
            for k in range(3):
                sg = cote(X, E)
                yield from C.saut(X, x=E.x - sg * 10.0, y=E.y + 32.0, h=30.0, dur=9, boule=True, atterrit=False)
                if k < 2:
                    yield from C.frappe(X, E, 'pietinement_pique', pw=2, res='block', pousse=5.0, recup=1, glisse=9999.0, vite=1.2)
                else:
                    yield from C.frappe(X, E, 'pietinement_pique', pw=3, reaction=dict(kind='sol', glisse=16.0, attente=8),
                                        recup=2, glisse=9999.0)
            yield from C.retombe(X)

        def p_course():
            """2,5D : ils COURENT côte à côte à travers la cour ; le faux Evan se rabat trois fois sur lui : deux chocs d'épaule
            (étincelles), et à la troisième le dash de flamme part"""
            yield from C.attendre(E, X, maxi=40)
            sg = -1 if (E.x + X.x) / 2.0 > 0 else 1                       # vers le côté le plus dégagé
            v = max(5.0, min(9.0, (500.0 - sg * (E.x if sg * E.x > sg * X.x else X.x)) / 48.0))
            for a in (E, X):
                C._libere(a); a.air = False; a.y = C.sol; a.rot = 0.0; a.face = sg
                a.trail_n = 3; a.trail_alpha = 0.35; a.trail_step = 1
            E.play('sprint', fps=24, loop='loop'); X.play('sprint', fps=26, loop='loop')
            C.son('dash', 0.6, at=E); C.effet('vent', 0, 0, 0.5, 'white', 0.0 if sg > 0 else 180.0, dur=40)
            R.meneur = E
            x0 = X.x
            for i in range(1, 9):                                         # il prend le couloir du fond, un peu devant
                u = i / 8.0
                E.x = C._borne(E.x + sg * v); X.x = C._borne(x0 + ((E.x + sg * 12.0) - x0) * u); X.d = 34.0 * u
                if i % 3 == 0: poussiere(E.x - sg * 6.0, 0.25, sens=-sg)
                yield 1
            for k in range(3):
                for i in range(1, 7):
                    E.x = C._borne(E.x + sg * v); X.x = C._borne(X.x + sg * v)
                    if i % 3 == 0: poussiere(E.x - sg * 6.0, 0.25, sens=-sg); poussiere(X.x - sg * 6.0, 0.25, d=X.d, sens=-sg)
                    yield 1
                for i in range(1, 4):                                     # il se rabat sur lui
                    E.x = C._borne(E.x + sg * v); X.x = C._borne(X.x + sg * v); X.d = 34.0 * (1.0 - i / 3.0)
                    yield 1
                if k == 2: break
                xm = (E.x + X.x) / 2.0
                C.effet('etincelles', xm, 22.0, 0.6, 'white', 90.0); C.effet('choc', xm, 22.0, 0.5, 'blue', 0.0)
                C.son('garde', 0.8, at=xm); C.son('coup2', 0.6, at=xm, coup=2); R.coup(0.0, 0.3, 0.4); E.flash(1, 0.5); X.flash(1, 0.5)
                for i in range(1, 4):                                     # … et s'écarte
                    E.x = C._borne(E.x + sg * v); X.x = C._borne(X.x + sg * v); X.d = 34.0 * (i / 3.0)
                    yield 1
            for a in (E, X): a.trail_n = 0
            X.d = 0.0
            C._libere(E); E.look(X); C._pose(E, 'skid')
            yield from C.frappe(X, E, 'dash_flamme', pw=3, reaction=envol(15.0, 4.6, 'sol'), glisse=9999.0, recup=3)

        def p_combo_poings():
            """le vrai combo de poings de sa planche, joué en entier ; le pied montant décolle Erzo ; cueilli en l'air, chassé
            au loin… il se rétablit en dérapant"""
            k = pre(X, 'combo_poings')
            t = D.go(C.frappe(X, E, 'combo_poings', pw=2, reaction='aucune'))
            n = 0
            while t.alive and n < 60:
                n += 1
                if n > k + 2 and (n - k) % 4 == 0:
                    hx = (E.x + X.x) / 2.0
                    C.effet('choc', hx, 20.0, 0.4, 'blue', 0.0); C.son('coup1', 0.6, at=hx, coup=1); E.flash(1, 0.5); E.jit = 0.6
                yield 1
            E.jit = 0.0
            yield from C.frappe(X, E, 'uppercut_pied_montant', pw=3, reaction=haut(64.0, 8.0, 7, 16), glisse=9999.0, recup=1)
            yield from C.rejoint(X, E, dur=6)
            yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, reaction='aucune', glisse=9999.0, recup=2, vite=1.2)
            sg = cote(X, E)
            E.face = -sg
            yield from C.vol(E, C._borne(E.x + sg * 120.0), 26.0, dur=10, arc=6.0, rot=10.0 * sg, pose='hurt', courbe='out3')
            t = D.go(C.retombe(X))
            yield from C.retablit(E, X, dist=34.0, dur=9)
            yield from D.join(t)

        def p_feinte():
            """Erzo frappe : l'autre est déjà dans son dos (le poing dans les reins) ; Erzo se retourne en frappant : évité d'un
            bond en arrière, et le dash de flamme part"""
            yield from C.evite(X, E, 'grand_direct', facon='dos')
            yield from C.frappe(X, E, 'coup_de_poing_fort', pw=3, reaction=recul(36.0, 9), glisse=9999.0, recup=2, vite=1.2)
            yield from C.attendre(E, maxi=14)
            yield from C.evite(X, E, 'coup_de_pied_avant', facon='arriere', dist=46.0)
            yield from C.frappe(X, E, 'dash_flamme', pw=3, reaction=envol(15.0, 4.8, 'pieds'), recup=2)
            yield from C.attendre(E, maxi=50)

        def p_prise():
            """le coup de pied haut : jambe ATTRAPÉE ; Erzo le fait passer par-dessus lui et le plante dans la cour ; il rebondit,
            le direct le cueille"""
            yield from C.frappe(X, E, 'coup_de_pied_haut', pw=2, res='block', recup=0, pousse=0.0, garde_v=SAISIE)
            fige(X, 'coup_de_pied_haut'); X.jit = 0.6; C.son('garde', 0.6, at=E)
            yield 6
            X.jit = 0.0
            sg = cote(E, X)
            C._libere(X); C._pose(X, 'air' if C.a_role(X, 'air') else 'hurt', air=True)
            X.trail_n = 3; X.trail_alpha = 0.35; X.trail_step = 1
            C.son('whoosh3', 0.7, at=E); R.meneur = E
            for i in range(1, 10):                                        # demi-cercle au-dessus de sa tête (jamais retourné)
                th = math.pi * ease(i / 9.0, 'in')
                X.x = C._borne(E.x + sg * 27.0 * math.cos(th)); X.y = E.y + 8.0 + 34.0 * math.sin(th); X.d = 8.0 * math.sin(th)
                X.rot = -sg * 12.0 * math.sin(th)
                if i == 5: E.face = -sg
                yield 1
            X.d = 0.0; X.rot = 0.0; X.trail_n = 0; X.y = C.sol; X.air = False
            C._crash(X.x, 0.8); C._pose(X, 'down'); R.coup(0.0, -0.6, 0.7)
            decor2.degat(D, X.x, 'fissure', 34.0)
            yield 5
            S.act(X, C._r_haut(X, -sg, hauteur=24.0, dx=2.0, montee=4, flotte=3))
            yield 3
            yield from C.frappe(E, X, 'direct_gauche', pw=3, reaction=envol(15.0, 4.6, 'sol'), glisse=9999.0, recup=3, vite=1.3)

        def p_anti_aerien():
            """homing attack : parée une fois ; à la deuxième, l'uppercut d'Erzo cueille la boule en plein vol ; le direct à la
            retombée"""
            sg = cote(X, E)
            yield from C.saut(X, x=E.x - sg * 46.0, y=E.y + 44.0, h=14.0, dur=int(max(6, min(16, abs(E.x - X.x) / 22.0))), boule=True,
                              atterrit=False)
            yield from C.frappe(X, E, 'homing_attack', pw=2, res='block', pousse=6.0, vite=1.35, recup=1, glisse=9999.0)
            yield from C.saut(X, x=E.x - sg * 62.0, y=E.y + 56.0, h=10.0, dur=8, boule=True, atterrit=False)
            k = pre(E, 'uppercut_tournoyant')
            C._joue(X, 'ball', fps=30, loop='loop', air=True)
            D.go(C.glisse(X, dx=(E.x - sg * 22.0) - X.x, dy=(E.y + 26.0) - X.y, dur=k, courbe='in'))
            yield from C.frappe(E, X, 'uppercut_tournoyant', pw=4, reaction=haut(84.0, 10.0, 8, 10), glisse=9999.0, recup=2)
            C._libere(E); E.y = C.sol; E.air = False; garde(E); E.look(X)
            n = 0
            while n < 36 and not (n > 9 and X.y < 46.0):
                n += 1; yield 1
            yield from C.frappe(E, X, 'grand_direct', pw=4, reaction=envol(18.0, 4.4, 'sol'), glisse=9999.0, recup=3)

        def p_bond_explosif():
            """Erzo pare deux coups, puis le BOND EXPLOSIF (l'uppercut qui décolle) ; là-haut, son pied le rabat dans la cour"""
            yield from chaine(X, E, 'coup_de_poing!', 'coup_de_pied!', pw_fin=1, pousse=4.0)
            yield from C.frappe(E, X, 'bond_explosif_uppercut', pw=4, reaction=haut(92.0, 6.0, 8, 26), glisse=9999.0, recup=2)
            yield from C.rejoint(E, X, dur=6)
            yield from C.frappe(E, X, 'coup_de_pied_avant', pw=4, reaction=dict(kind='bas', angle=40.0), glisse=9999.0, recup=3)
            yield from C.retombe(E)

        def p_attrape_boule():
            """homing attack sur Erzo, qui ne bronche pas (deux rebonds sur ses gants) ; la troisième fois il ATTRAPE la boule
            à deux mains et la plante dans le sol ; le direct"""
            for k in range(3):
                sg = cote(X, E)
                yield from C.saut(X, x=E.x - sg * 46.0, y=E.y + 44.0, h=14.0, dur=int(max(6, min(14, abs(E.x - X.x) / 22.0))),
                                  boule=True, atterrit=False)
                yield from C.frappe(X, E, 'homing_attack', pw=2, res='block', pousse=2.0 if k < 2 else 0.0, vite=1.35,
                                    recup=1 if k < 2 else 0, glisse=9999.0, garde_v=None if k < 2 else SAISIE)
            sg = cote(E, X)
            C._libere(X); C._joue(X, 'ball', fps=30, loop='loop', air=True); X.jit = 0.8
            C.son('garde', 0.8, at=E)
            yield 6
            X.jit = 0.0
            x0, y0 = X.x, X.y
            for i in range(1, 5):
                u = i / 4.0
                X.x = x0 + (E.x + sg * 24.0 - x0) * u; X.y = y0 + (C.sol - y0) * u * u
                yield 1
            X.air = False; X.y = C.sol; C._crash(X.x, 0.9); C._pose(X, 'down'); R.coup(0.0, -0.6, 0.8)
            decor2.degat(D, X.x, 'fissure', 36.0)
            yield 5
            S.act(X, C._r_haut(X, sg, hauteur=26.0, dx=2.0, montee=4, flotte=3))
            yield 3
            yield from C.frappe(E, X, 'grand_direct_b', pw=3, reaction=envol(16.0, 4.6, 'sol'), glisse=9999.0, recup=3, vite=1.2)

        def p_marteau():
            """le marteau de feu (le vrai coup de sa planche) sur la garde de l'autre : la garde cède ; deux directs"""
            yield from C.frappe(E, X, 'marteau_enflamme', pw=4, res='block', pousse=44.0, recup=3, vite=1.25)
            yield from C.attendre(X, maxi=10)
            yield from chaine(E, X, 'grand_direct_b', 'grand_direct', fin=envol(17.0, 4.8, 'sol'), vite=1.15, pw_fin=4)

        def p_double():
            """trop vite pour lui : un coup devant, un coup derrière, un coup devant (il disparaît entre chaque) ; le piqué
            final, Erzo le pare"""
            yield from C.frappe(X, E, 'coup_de_poing', pw=2, reaction=recul(8.0, 4), recup=2)
            yield from C.teleport(X, derriere=E, ecart=30.0, vide=2)
            yield from C.frappe(X, E, 'coup_de_pied', pw=2, reaction=recul(8.0, 4), glisse=9999.0, recup=2)
            yield from C.teleport(X, derriere=E, ecart=30.0, vide=2)
            yield from C.frappe(X, E, 'coup_de_poing_2', pw=2, reaction=recul(8.0, 4), glisse=9999.0, recup=2)
            sg = cote(X, E)
            yield from C.teleport(X, x=E.x - sg * 26.0, y=E.y + 60.0, vide=2)
            X.look(E); garde(E); E.look(X)
            yield from C.frappe(X, E, 'coup_en_pique', pw=3, res='block', pousse=14.0, glisse=9999.0, recup=2)
            yield from C.saut(X, x=C._borne(X.x - sg * 44.0), h=26.0, dur=9)
            garde(X); X.look(E)

        def p_saute_mouton():
            """il lui saute sur la tête, rebondit, retombe dans son dos, le fauche d'une glissade… et souffle sur ses doigts"""
            sg = cote(X, E)
            if abs(X.x - E.x) > 130.0: yield from C._fonce(X, E, marge=90.0)
            yield from C.saut(X, x=E.x - sg * 8.0, y=E.y + 36.0, h=20.0, dur=9, atterrit=False)
            yield from C.frappe(X, E, 'pietinement_pique', pw=2, reaction='aucune', glisse=9999.0, recup=1)
            E.jit = 0.5
            yield from C.saut(X, x=C._borne(E.x + sg * 58.0), h=30.0, dur=10)
            E.jit = 0.0
            X.look(E)
            yield from C.frappe(X, E, 'balayette_glissee', pw=3, reaction=dict(kind='sol', glisse=12.0, attente=10), glisse=9999.0,
                                recup=2)
            X.look(E); X.play('souffle_sur_doigts', fps=16, loop='once')
            yield 12

        def p_duel_de_charges():
            """dash de flamme contre charge de feu : le choc au milieu de la cour ; Erzo repart le premier"""
            yield from C.clash(X, E, 'dash_flamme', 'charge_enflammee', pw=4, ralenti=None, recul=70.0)
            yield from C.attendre(E, maxi=14)
            yield from chaine(E, X, 'direct_gauche', 'coup_de_pied_avant', fin=envol(14.0, 4.8, 'pieds'), vite=1.2)

        def p_pave():
            """Erzo ARRACHE une dalle de la cour et la lance ; l'autre la brise d'un coup de pied… Erzo arrivait derrière"""
            if abs(X.x - E.x) < 150.0:
                yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, reaction=recul(120.0, 16), recup=2)
            sg = cote(E, X)
            C._libere(E); E.look(X); E.play('reception_lourde_poings_au_sol', fps=18, loop='once')
            C._crash(E.x + sg * 14.0, 0.6, cratere=False); decor2.degat(D, E.x + sg * 14.0, 'fissure', 30.0)
            yield 6
            b = C.bloc(E.x + sg * 18.0, C.sol + 8.0, 0.0, 17.0)
            E.pose('bras_tendus_devant', 0)
            C.effet('debris', E.x + sg * 18.0, C.sol + 3.0, 0.7); C.son('craque', 0.8, at=E)
            for i in range(1, 6):                                         # il la soulève
                C.bouge(b, y=C.sol + 8.0 + 16.0 * i / 5.0, rot=-sg * 3.0 * i)
                yield 1
            garde(X); X.look(E)
            E.play('grand_direct', fps=18, loop='once'); C.son('whoosh3', 0.8, at=E)       # … et l'envoie du poing
            yield 3
            C.son('coup3', 0.8, at=E, coup=3); C.effet('choc', b['x'], b['y'], 0.6, 'fire', 0.0)
            k = pre(X, 'coup_de_pied_haut')
            x1 = X.x - sg * 30.0
            n = max(k + 1, int(abs(x1 - b['x']) / 20.0))
            x0 = b['x']
            E.play('sprint', fps=24, loop='loop'); xe = E.x
            for i in range(1, n + 1):
                u = i / float(n)
                C.bouge(b, x=x0 + (x1 - x0) * u, rot=-sg * (15.0 + 22.0 * i))
                E.x = xe + (x1 - sg * 60.0 - xe) * u                      # Erzo court derrière sa dalle
                if i == n - k: X.play('coup_de_pied_haut', fps=S.move_def(X, 'coup_de_pied_haut')['fps'], loop='once')
                if i % 3 == 0: poussiere(E.x - sg * 6.0, 0.25, sens=-sg)
                yield 1
            C.casse(b, 1.0, sens=sg)
            C.effet('choc', x1, b['y'], 0.8, 'blue', 0.0); C.son('coup3', 0.8, at=x1, coup=3); R.coup(-sg, 0.0, 0.5)
            yield 2
            yield from C.frappe(E, X, 'grand_direct_b', pw=4, reaction=envol(18.0, 4.8, 'sol'), glisse=9999.0, recup=3, vite=1.2)

        def p_boule_folle():
            """fou de rage, il le traverse en boule, encore… la troisième fois, Erzo SHOOTE dedans"""
            C._libere(X); X.look(E); X.play('spin_dash_charge', fps=30, loop='loop'); C.son('charge', 0.5, at=X)
            for i in range(7):
                if i % 3 == 0: poussiere(X.x - 8.0 * X.face, 0.6, sens=-X.face)
                yield 1
            yield from C.traverse(X, E, 'ball', pw=2, reaction=recul(10.0, 5), vitesse=22.0, depasse=66.0, air=False)
            yield from C.traverse(X, E, 'ball', pw=2, res='block', vitesse=22.0, depasse=66.0, air=False)
            k = pre(E, 'coup_de_pied_avant')
            X.look(E); sg = X.face
            C._joue(X, 'ball', fps=30, loop='loop', air=False)
            X.trail_n = 5; X.trail_alpha = 0.45; X.trail_step = 1; C.son('dash', 0.6, at=X)
            dist = max(0.0, abs(E.x - X.x) - 26.0)
            n = max(k, int(dist / 22.0))
            D.go(C.glisse(X, dx=sg * dist, dur=n, courbe='lin'))
            E.look(X)
            yield max(0, n - k)
            X.trail_n = 0
            yield from C.frappe(E, X, 'coup_de_pied_avant', pw=4, reaction=envol(21.0, 6.0, 'sol'), glisse=9999.0, recup=3)

        def p_rattrape():
            """Tango s'élève pour reprendre de la distance : Erzo saute, l'ATTRAPE par la jambe et le rabat dans la cour"""
            sg = cote(E, X)
            C._libere(X); X.air = True; X.look(E); X.pose('levitation_bras_ecartes'); C.son('whoosh2', 0.5, at=X)
            t = D.go(C.glisse(X, dx=sg * 26.0, dy=64.0 - X.y, dur=11, courbe='out3'))
            yield 5
            C._libere(E); E.look(X); E.air = True; E.rot = 0.0; E.pose('saute_pour_attraper', 0); C.son('whoosh2', 0.6, at=E)
            poussiere(E.x, 0.4)
            yield from D.join(t)
            x0 = E.x
            for i in range(1, 8):
                u = ease(i / 7.0, 'out3')
                E.x = x0 + (X.x - sg * 15.0 - x0) * u; E.y = C.sol + (X.y - 20.0) * u
                if i == 5: E.pose('saute_pour_attraper', 1)
                yield 1
            prend(E, SAISIE); X.pose('touche', 0); X.jit = 0.7
            C.son('garde', 0.8, at=E); C.effet('etincelles', X.x - sg * 6.0, X.y + 4.0, 0.5, 'white', 0.0); R.coup(0.0, 0.3, 0.4)
            yield 5
            X.jit = 0.0
            xe, ye, xx, yx = E.x, E.y, X.x, X.y
            for i in range(1, 7):                                         # il le rabat : Tango d'abord, Erzo derrière
                u = (i / 6.0) ** 2
                X.x = C._borne(xx + sg * 26.0 * u); X.y = yx + (C.sol - yx) * u
                E.x = xe + sg * 4.0 * u; E.y = ye + (C.sol - ye) * u
                yield 1
            X.y = C.sol; X.air = False; C._crash(X.x, 0.9); C._pose(X, 'down'); R.coup(0.0, -0.6, 0.8)
            E.y = C.sol; E.air = False; E.play('atterrit', fps=16, loop='once'); poussiere(E.x, 0.4)
            S.act(X, C._r_sol(X, sg, glisse=14.0, releve=True, attente=8))
            yield 6
            garde(E); E.look(X)

        # =========================================================================================== 0. face à face
        garde(E, X); face(E, X)
        B = [C.banc(X0V + (MUR[0] - X0V) * d / 545.0, d) for d in (120.0, 240.0, 360.0)]
        C.plan('PL', E, X, coupe=True, pousse=0.02, w=3.0, note='la cour : Erzo face au faux Evan')
        F.info('TERMINUS · POSTE DE SÉCURITÉ', 'CAM 04 — COUR DE FPE', pos='hg', dur=200)
        yield 22
        yield F.bg(1, pos='haut') + 2                                   # Darky : « Oh, il va le défoncer. »
        C.plan('PR', X, dx=0.12, pousse=0.05, note='le faux Evan')
        X.pose('pret_poings')
        yield from F.L(2, pause=2, pos='haut')                          # Sasaki : « Attends, c'est Tango, là ? »
        C.plan('TGP', X, cadre='tete', pousse=0.04, note='ses yeux rouges')
        yield from F.L(3, pause=2, pos='bas')                           # Darky : « Ouais ! Regarde ses yeux ! »
        C.plan('PR', E, hc=9.0, dx=-0.12, pousse=0.04, note='Erzo')
        E.pose('colere_garde_face')
        yield F.bg(5, pos='cri') - 6                                    # Darky : « GO ERZO ! »
        garde(E, X)
        C.auto()
        F.bg(6, pos='cri')                                              # Sasaki : « GO, GO ! » (sur les premiers chants)
        yield from C.jusqua(F0)
        D.mark('musique')

        # =========================================================================================== 1. intro (0 – 8 s)
        yield from jq(0.7)
        # 9 : il fonce ; Erzo passe sous le premier coup, pare le deuxième et le lui rend en pleine figure
        yield from C.evite(E, X, 'coup_de_poing', facon='baisse', pose=BAISSE, tenue=4)
        garde(E)
        yield from C.renvoi(E, X, 'coup_de_poing_2', 'grand_direct_b', pw=3, reaction=recul(62.0, 13))
        yield from C.attendre(X, maxi=24)
        X.look(E)                                                       # 10 : il regarde son poing, souffle dessus
        C.plan('PM', X, dx=0.08 * X.face, pousse=0.06, note='il regarde son poing')
        X.play('souffle_sur_doigts', fps=14, loop='once')
        yield 26
        C._libere(E); E.look(X); E.rot = 0.0                            # 11 : « Allez, viens ! »
        C.plan('PM', E, hc=9.0, dx=-0.10 * E.face, pousse=0.06, note='Erzo : allez, viens')
        mus(-3.0)
        yield from F.L(11, geste='poings_entrechoques', pause=1, pos='bas')
        mus(0.0, rampe=30)
        garde(E, X); face(E, X)
        C.auto()
        yield from face_a_face(32)                                      # ils se tournent autour, sur la fin des chants
        D.mark('couplet1')

        # =========================================================================================== 2. couplet 1 (8 – 66 s)
        # 12 : le faux Evan multiplie les attaques, trop vite pour Erzo… qui le lit de mieux en mieux. Huit phrases, huit idées.
        # a) LA VITESSE : cinq coups dont un seul paré ; Erzo part en arrière et se rétablit sur ses pieds
        yield from ancre('a vitesse')
        yield from chaine(X, E, 'coup_de_poing!', 'coup_de_poing_2', 'coup_de_pied', 'crochet_trainee', 'coup_de_pied_haut',
                          fin=envol(15.0, 4.6, 'pieds'))
        # b) HOMING ATTACK : trois rebonds, le dernier le couche
        yield from ancre('b homing')
        yield from C.homing(X, E, n=3, pw=2, fin=dict(kind='sol', glisse=24.0, attente=10))
        yield from C.retombe(X)
        # LES REBONDS : la boule retombe trois fois sur sa garde
        yield from ancre('rebonds')
        yield from p_rebonds()
        # c) PAR-DESSUS : Erzo attaque, l'autre lui saute par-dessus ; spin dash, combo en l'air, écrasé au sol
        yield from ancre('c par-dessus')
        yield from C.evite(X, E, 'direct_gauche', facon='saut')
        yield from C.frappe(X, E, 'coup_de_pied', pw=3, reaction=recul(44.0, 11), glisse=9999.0, recup=2)
        C._libere(X); X.look(E); X.play('spin_dash_charge', fps=30, loop='loop'); C.son('charge', 0.5, at=X)
        for i in range(10):
            if i % 3 == 0: poussiere(X.x - 8.0 * X.face, 0.6, sens=-X.face)
            yield 1
        yield from C.traverse(X, E, 'ball', pw=3, reaction=haut(96.0, 6.0, 9, 34), vitesse=22.0, depasse=36.0, air=False)
        yield from C.rejoint(X, E)
        yield from C.combo_aerien(X, E, coups=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'])
        yield from C.smash(X, E, 'coup_en_pique', pw=4, ralenti=None)
        # LA COURSE (2,5D) : côte à côte à travers la cour
        yield from ancre('la course')
        yield from p_course()
        # d) PING-PONG : projeté, cueilli de l'autre côté, renvoyé… la troisième fois Erzo retombe sur ses pieds, pare, et rend
        yield from ancre('d ping-pong')
        yield from C.frappe(X, E, 'dash_flamme', pw=4, reaction=envol(20.0, 5.0, 'sol', releve=False), recup=2)
        yield 5
        yield from C.teleport(X, derriere=E, ecart=58.0)
        yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, reaction=envol(17.0, 6.0, 'pieds'), glisse=9999.0, recup=2, vite=1.2)
        yield 7
        yield from C.teleport(X, derriere=E, ecart=64.0)
        yield from C.attendre(E, maxi=30)
        yield from C.renvoi(E, X, 'coup_de_poing', 'uppercut_tournoyant', pw=3, reaction=haut(58.0, 12.0, 8, 6))
        # LE DOUBLE : devant, derrière, devant
        yield from ancre('le double')
        yield from p_double()
        # LE COMBO DE POINGS de sa planche, en entier
        yield from ancre('combo de poings')
        yield from p_combo_poings()
        # e) SA GARDE TIENT : quatre coups parés ; fauché, relancé du pied… et c'est Erzo qui frappe là-haut
        yield from ancre('e sa garde tient')
        yield from chaine(X, E, 'coup_de_poing!', 'coup_de_pied!', 'coup_de_poing_2!', 'crochet_trainee!', pw_fin=2, pousse=5.0)
        yield from C.frappe(X, E, 'balayette_glissee', pw=2, reaction=haut(24.0, 3.0, 5, 2), glisse=9999.0, recup=1)
        yield from C.frappe(X, E, 'uppercut_pied_montant', pw=3, reaction=haut(72.0, 10.0, 8, 30), glisse=9999.0, recup=2)
        yield from C.rejoint(X, E, dur=7)
        yield from C.frappe(E, X, 'plongeon_poing_en_avant', pw=4, reaction=dict(kind='bas', angle=42.0), glisse=9999.0, recup=3,
                            vite=1.15)
        yield from C.retombe(E)
        # LA FEINTE : dans son dos
        yield from ancre('la feinte')
        yield from p_feinte()
        # SAUTE-MOUTON : il se sert de lui comme d'un tremplin
        yield from ancre('saute-mouton')
        yield from p_saute_mouton()
        # f) POING CONTRE POING : le choc, puis l'échange à toute vitesse ; la vitesse finit par passer
        yield from ancre('f poing contre poing')
        yield from C.clash(X, E, 'coup_de_poing_fort', 'grand_direct', pw=3, ralenti=None)
        yield from C.rafale(X, E, dur=44, coupsA=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2'],
                            coupsB=['direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant'])
        yield from C.frappe(X, E, 'crochet_trainee', pw=3, reaction=envol(17.0, 4.2, 'sol'), glisse=9999.0, recup=3)
        # LA PRISE : Erzo commence à le lire (jambe attrapée)
        yield from ancre('la prise')
        yield from p_prise()
        # g) AUTOUR DE LUI : il tourne autour d'Erzo (2,5D), trois coups de trois côtés, tous parés ; le quatrième lui revient
        yield from ancre('g autour de lui')
        for i, mv in enumerate(('coup_de_pied', 'coup_de_poing_2', 'coup_de_pied_haut')):
            if abs(X.x - E.x) > 70.0: yield from C._fonce(X, E, marge=40.0)
            yield from C.tourne(X, E, dur=7, devant=(i % 2 == 1), fin_garde=False)
            yield from C.frappe(X, E, mv, pw=2, res='block', pousse=3.0, glisse=9999.0, recup=1, vite=1.2)
        yield from C.tourne(X, E, dur=7, fin_garde=False)
        yield from C.renvoi(E, X, 'coup_de_poing_fort', 'grand_direct', pw=4, reaction=envol(19.0, 4.8, 'sol'))
        yield from C._fonce(E, X, marge=46.0)                           # … et Erzo lui court après : cueilli quand il se relève
        C._pose(E, 'guard')
        yield from C.attendre(X, maxi=45)
        yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, reaction=recul(50.0, 12), recup=3)
        # LE DUEL DE CHARGES : flamme contre flamme
        yield from ancre('duel de charges')
        yield from p_duel_de_charges()
        # L'ANTI-AÉRIEN : la homing attack ne passe plus
        yield from ancre('anti-aérien')
        yield from p_anti_aerien()
        # h) ILS SE CROISENT : deux passes (étincelles), à la troisième le direct d'Erzo porte
        yield from ancre('h ils se croisent')
        yield from C.croise(X, E, 'coup_de_poing', 'direct_rapide_b')
        yield from C.croise(X, E, 'coup_de_pied', 'grand_direct_b')
        yield from C.croise(X, E, 'coup_de_poing_fort', 'grand_direct', gagne=E, pw=3, reaction=envol(14.0, 5.0, 'pieds'))
        # LE BOND EXPLOSIF : Erzo prend la main
        yield from ancre('bond explosif')
        yield from p_bond_explosif()
        yield from C.attendre(E, X, maxi=70)
        D.mark('fin_couplet1')

        # =========================================================================================== 3. la suite d'Evan (66 – 69,8 s)
        kx = pre(X, 'coup_de_poing_fort'); ke = pre(E, 'grand_direct')
        f_dash = T(69.8) - (ke + 8 + kx + 5)                            # image où il doit s'élancer pour le direct de 69,8 s
        yield from ancre('la suite d\'Evan', (f_dash - 50 - F0) / FPS)
        yield from replace(-62.0, 46.0, dur=8)
        yield from C.saut(X, h=13.0, dur=8)                             # 13 : petit saut
        garde(X); poussiere(X.x + 4 * X.face, 0.3)
        yield 3
        E.pose('arme_le_poing')                                         # 14 : Erzo a reconnu le mouvement : il arme AVANT
        R.serre = 1.12
        yield from C.jusqua(f_dash)
        yield from C._fonce(X, E, marge=44.0)                           # accélération, direct au visage
        yield from C.frappe(X, E, 'coup_de_poing_fort', pw=3, res='block', glisse=9999.0, pousse=0.0, recup=0, garde_v='arme_le_poing')
        fige(X, 'coup_de_poing_fort')                                   # 15 : il absorbe, les deux pieds au sol
        poussiere(E.x - 6 * E.face, 0.5, sens=-E.face)
        yield from a_temps(69.8, E, X, 'grand_direct', pw=5, reaction='aucune', recup=5)      # … et renvoie tout dans le ventre
        R.serre = 1.0
        D.mark('renvoi')
        # 16 : à travers les bancs, jusqu'au mur (plan large fixe, en profondeur : on le voit traverser toute la cour)
        C.plan(4.3, (-78.0, 62.0, 230.0), cadre='corps', suit=False, note='à travers les bancs, jusqu\'au mur')

        def bancs():
            for b in B:
                while X.d < b['d'] - 12: yield 1
                C.casse(b, 0.9); R.coup(1.0, 0.0, 0.5)
        D.go(bancs())
        X.face = -1
        yield from C.vol(X, MUR[0], MUR[1], d=545.0, dur=25, arc=26.0, rot=12.0)
        C.choc_decor(MUR[0], MUR[1] + 18.0, d=556.0, force=1.0, mur=True)
        yield 7
        yield from C.vol(X, MUR[0], 0.0, d=508.0, dur=11, courbe='in', trainee=False)
        C.prof = 508.0
        poussiere(MUR[0], 1.0, d=508.0); C.son('chute', 0.8, at=MUR[0])
        X.air = False; C._pose(X, 'down')
        C.prof = 0.0

        # =========================================================================================== 4. pré-refrain 1 (70 – 79 s)
        garde(E); E.face = -1 if X.x < E.x else 1                       # 17 : Erzo, les deux pieds au sol
        yield 16
        # il jaillit des gravats en boule, du fond de la cour (2,5D) ; Erzo la reçoit sur sa garde et recule, les pieds plantés
        C._libere(X); X.air = False; X.y = C.sol; X.face = 1 if E.x > X.x else -1; X.rot = 0.0
        X.play('spin_dash_charge', fps=30, loop='loop')
        C.son('charge', 0.5, at=X)
        for i in range(9):
            if i % 3 == 0: poussiere(X.x - 8.0, 0.7, d=508.0)
            yield 1
        C._joue(X, 'ball', fps=30, loop='loop', air=True)
        X.trail_n = 6; X.trail_alpha = 0.5; X.trail_step = 1
        C.son('dash', 0.9, at=X); C.effet('vent', 0, 0, 0.7, 'white', 0.0, dur=10)
        s = cote(X, E)
        E.look(X)
        yield from C.glisse(X, dx=(E.x - s * 15.0) - X.x, dd=-508.0, dur=11, courbe='in')
        X.trail_n = 0
        hx = E.x - s * 8.0
        C._libere(E); E.look(X); C._pose(E, 'guard')
        C.effet('etincelles', hx, 20.0, 0.8, 'white', 180.0 if s > 0 else 0.0); C.effet('choc', hx, 20.0, 0.8, 'blue', 0.0)
        C.son('garde', 0.9, at=hx); C.son('coup3', 0.7, at=hx, coup=3); R.coup(float(s), 0.0, 0.7)
        S.act(E, C._r_recul(E, s, 52.0, 12, poussiere=True))
        C.auto(coupe=False)
        yield from C.saut(X, x=X.x - s * 44.0, h=44.0, dur=13, boule=True)      # la boule rebondit haut et retombe
        garde(X); X.look(E)
        # 18 : une rafale sur sa garde, Erzo recule pas à pas… le coup de pied haut : jambe attrapée
        yield from ancre('rafale sur sa garde', 73.6)
        yield from chaine(X, E, 'coup_de_poing!', 'coup_de_pied!', 'coup_de_poing_2!', 'crochet_trainee!', 'coup_de_poing!',
                          'coup_de_pied!', pw_fin=1, pousse=9.0)
        # Erzo répond enfin : son direct passe dans le vide (l'autre lui saute par-dessus) et la rafale reprend dans son dos
        kh = pre(X, 'coup_de_pied_haut')
        tour = 0
        while reste(77.5) - kh > 24 and tour < 6:
            if reste(77.5) - kh > 52:                                    # … trois réponses, trois esquives différentes
                yield from C.evite(X, E, ('direct_gauche', 'coup_de_pied_avant', 'grand_direct_b')[tour % 3],
                                   facon=('saut', 'arriere', 'dos')[tour % 3])
                E.look(X); X.look(E)
            yield from chaine(X, E, *(('coup_de_pied!', 'coup_de_poing_2!', 'crochet_trainee!'),
                                      ('coup_de_poing!', 'coup_de_pied!', 'coup_de_poing_2!'))[tour % 2], pw_fin=1, pousse=7.0)
            tour += 1
        garde(X); X.look(E)
        st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images' % ('la jambe attrapée', 77.5, (D.f + kh - F0) / FPS,
                                                                                 reste(77.5) - kh))
        yield from jq(77.5, kh)
        yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, res='block', recup=0, pousse=0.0, garde_v=SAISIE, glisse=9999.0)
        fige(X, 'coup_de_pied_haut')
        X.jit = 0.6; C.son('garde', 0.6, at=E)
        yield 11
        X.jit = 0.0
        # … il le fait tourner autour de lui et le lâche sur le premier temps du refrain
        n = max(18, reste(79.0))
        yield from C.balance(E, X, tours=2.0 if n >= 26 else 1.5, dur=n, rayon=27.0, pose_profil=SAISIE,
                             lache=dict(vx=17.0, vy=7.0, releve=False))
        D.mark('refrain1')

        # =========================================================================================== 5. refrain 1 (79 – 108,4 s)
        # 20 : Erzo mène. Cinq idées, toutes à lui : il ne vole pas, il ne va pas vite… mais rien ne l'arrête.
        C.auto()
        # a) LA CHARGE DE FEU : il le cueille à la retombée, trois coups lourds
        yield from C.frappe(E, X, 'charge_enflammee', pw=4, reaction=envol(13.0, 5.0, 'pieds'), recup=2)
        yield from C.attendre(X, maxi=40)
        yield from chaine(E, X, 'direct_gauche', 'grand_direct_b', 'coup_de_pied_avant', fin=envol(16.0, 4.4, 'sol'), vite=1.15)
        # b) LES DEUX POINGS DANS LE SOL : il bondit, retombe les poings en avant ; la cour se soulève sous l'autre
        yield from ancre('b poings dans le sol')
        yield from seisme()
        yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, reaction=envol(15.0, 5.0, 'pieds'), glisse=9999.0, recup=2)
        # c) DANS SON DOS : l'autre disparaît, reparaît derrière lui… la ruade part sans qu'Erzo se retourne
        yield from ancre('c dans son dos')
        yield from chaine(X, E, 'coup_de_poing!', 'coup_de_pied!', pw_fin=1, pousse=4.0)
        yield from C.teleport(X, derriere=E, ecart=30.0, vide=2)
        yield from C.frappe(E, X, 'ruade', pw=4, reaction=envol(18.0, 4.6, 'sol'), glisse=9999.0, recup=3, vite=1.2)
        E.look(X)
        # c2) LA BOULE ATTRAPÉE : la homing attack rebondit sur ses gants ; la troisième, il l'attrape
        yield from ancre('c2 la boule attrapée')
        yield from p_attrape_boule()
        # d) LE BULLDOZER : les mains sur lui, il le pousse à travers toute la cour, puis le direct
        yield from ancre('d bulldozer')
        yield from C._fonce(E, X, marge=30.0)
        s = cote(E, X)
        if abs(X.x + s * 170.0) > 500.0: s = -s; yield from C.tourne(E, X, dur=7, fin_garde=False)
        yield from C.pousse_loin(E, X, dist=170.0, vitesse=10.0)
        yield from C.frappe(E, X, 'grand_direct', pw=4, reaction=envol(18.0, 5.0, 'sol'), glisse=9999.0, recup=3)
        # d1) LE PAVÉ : il arrache une dalle de la cour
        yield from ancre('le pavé')
        yield from p_pave()
        # d2) LE MARTEAU DE FEU : la garde de l'autre cède
        yield from ancre('d2 le marteau')
        yield from p_marteau()
        # f) LE FINAL (104,5 – 108,3 s) : uppercut, cueilli à la retombée, uppercut de feu, et le poing vers le bas
        yield from ancre('f final refrain 1', 104.49 - 1.2)
        yield from a_temps(104.49, E, X, 'uppercut_tournoyant', pw=4, recup=2, reaction=haut(66.0, 10.0, 7, 6))
        D.mark('ciel')
        C._libere(E); E.y = C.sol; E.air = False; garde(E); E.look(X)
        n = 0
        while n < 30 and not (n > 9 and X.y < 46.0):
            n += 1; yield 1
        yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, reaction=envol(13.0, 5.2, 'pieds'), glisse=9999.0, recup=1, vite=1.2)
        yield from C.attendre(X, maxi=40)
        yield from a_temps(107.72, E, X, 'uppercut_enflamme', pw=4, recup=1, reaction=haut(112.0, 6.0, 8, 40))
        yield from C.rejoint(E, X, dur=6)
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
        garde(E); E.look(X)
        C.auto()
        yield from C.releve(X)
        X.look(E); X.pose('charge_poings')                              # il se relève, fou de rage
        C.effet('onde', X.x, C.sol, 0.8, sol=True); C.son('onde', 0.7, at=X); R.coup(0.0, 0.4, 0.5)
        yield 8
        # il frappe n'importe comment : tout lui revient. Quatre erreurs, quatre réponses différentes.
        # a) trop large : Erzo passe dessous, crochet au corps
        yield from C.evite(E, X, 'coup_de_poing_fort', facon='baisse', pose=BAISSE, tenue=3)
        yield from C.frappe(E, X, 'grand_direct_b', pw=3, reaction=recul(40.0, 10), glisse=9999.0, recup=2, vite=1.2)
        # b) le pied : paré, et le coup de pied d'Erzo en retour
        yield from ancre('b paré, rendu')
        yield from C.renvoi(E, X, 'coup_de_pied_haut', 'coup_de_pied_avant', pw=3, reaction=envol(14.0, 4.8, 'pieds'))
        # c) d'en haut : il saute et pique ; Erzo s'efface d'un pas (2,5D), l'autre se plante dans le sol, cueilli à la relevée
        yield from ancre('c le piqué')
        if abs(X.x - E.x) > 120.0: yield from C._fonce(X, E, marge=90.0)
        yield from C.saut(X, x=E.x - cote(X, E) * 20.0, y=58.0, h=20.0, dur=9, atterrit=False)
        t = D.go(C.pas_de_cote(E, dd=30.0, dur=4, retour=6, attente=7))
        X.look(E); X.play('coup_en_pique', fps=16, loop='once'); C.son('whoosh2', 0.6, at=X)
        yield from C.glisse(X, dy=-X.y, dur=5, courbe='in')
        X.air = False; X.y = C.sol; C._crash(X.x, 0.6, cratere=False)
        X.pose('accroupi')
        yield from D.join(t)
        E.look(X)
        yield from C.frappe(E, X, 'uppercut_tournoyant', pw=3, reaction=haut(52.0, 16.0, 7, 4), glisse=9999.0, recup=2, vite=1.2)
        # c2) la boule folle : Erzo shoote dedans
        yield from ancre('boule folle')
        yield from p_boule_folle()
        yield from ancre('le visage', 123.0 - 1.0)
        if X.y <= C.sol + 1: X.look(E); X.pose('blesse_debout')
        yield from a_temps(123.0, E, X, 'grand_direct', pw=4, reaction='aucune', recup=6)       # en plein visage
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
        C.plan('PR', X, dx=0.05, pousse=0.08, note='le déguisement se fissure')
        yield from fissure(3, 2, 5)
        montre('evan2', 'blesse_debout')

        # =========================================================================================== 8. transition (124 – 134 s)
        # 25 : Erzo ne lui laisse pas le temps : trois coups sur les temps, chacun fait sauter un peu plus le déguisement…
        C.auto()
        for (m, mv) in ((124.7, 'direct_rapide_b'), (125.6, 'coup_de_pied_avant'), (126.5, 'grand_direct_b')):
            yield from a_temps(m, E, X, mv, pw=3, reaction='aucune', recup=2)
            yield from fissure(2, 2, 3, pas=4.0)
            montre('evan2', 'blesse_debout')
        # … le masque tombe (gros plan) ; le quatrième coup, Tango l'arrête de la paume
        ke = pre(E, 'grand_direct')
        garde(E); E.look(X)
        C.plan('PP', X, cadre='buste', dx=0.05, pousse=0.10, note='le masque tombe')
        while reste(127.6) > ke + 12: yield from fissure(1, 2, 3)
        montre('evan2', 'blesse_debout')
        C.auto()
        yield from jq(127.6, ke + 1)
        C.devient(X, 'tango', **REG_T); X.skin = None                    # Tango, lui-même
        X.look(E)
        D.flash(4, color=(120, 255, 140), alpha=0.7)
        yield 1
        yield from C.frappe(E, X, 'grand_direct', pw=4, res='block', glisse=9999.0, pousse=0.0, recup=0, garde_v='paume_stop')
        fige(E, 'grand_direct')
        D.mark('tango')
        C.effet('onde', X.x, X.y + 18.0, 1.1, 'green', 0.0); C.effet('onde', X.x, C.sol, 1.0, sol=True)
        C.effet('debris', X.x, X.y + 18.0, 0.8, pal='cristal'); C.son('explosion1', 0.8, at=X); C.son('onde', 0.7, at=X)
        R.coup(0.0, 0.5, 0.9); decor2.choc(D, X.x, 0.0, 0.8)
        C.plan(7.5, E, X, cadre='corps', pousse=0.08, note='il arrête son poing de la paume')
        E.jit = 0.5
        yield 15
        E.jit = 0.0
        C.auto(coupe=False)                                              # une poussée de la paume : Erzo traverse la cour en dérapant
        yield from C.frappe(X, E, 't_paume', pw=4, reaction=recul(96.0, 16), glisse=9999.0, recup=2)
        X.pose('tete_baissee_regard_noir')
        C.plan(27.0, X, cadre='tete', dx=0.06 * X.face, pousse=0.05, note='Tango')
        mus(-4.0)
        yield from F.L(26, acteur=X, pause=1, pos='bas')                # « C'est bon, j'ai compris. »
        mus(0.0)
        C.auto()
        garde(E); E.look(X); X.pose('bras_croises'); X.look(E)
        # Erzo repart à l'assaut : Tango n'est jamais là où il frappe (trois disparitions, trois endroits), puis une pichenette
        yield from tp_esquive('direct_gauche', derriere=E, ecart=52.0, pose='bras_croises')
        yield from tp_esquive('ruade', x=lambda: E.x + 4.0, y=lambda: 62.0, pose='levitation_bras_ecartes', vite=1.2)
        E.look(X)
        yield from saut_vide('bond_poing_leve', devant=E, ecart=96.0, pose=('idle_fait_signe_viens', 0))
        yield from C.tir(X, E, pw=2, res='block', pose=('pointe_du_doigt', 1), tenue=4)
        yield from ancre('le balayage', 134.0 - 1.0)
        garde(E); E.look(X)

        # =========================================================================================== 9. couplet 2 (134 – 158 s)
        # 27 : il vise les jambes ; Erzo perd l'équilibre ; la paume le cueille en l'air : propulsé contre le mur du fond
        yield from a_temps(134.0, X, E, 't_glissade', pw=2, reaction='aucune', recup=2)
        D.mark('balayage')
        C._libere(E); E.air = True; E.pose('vacille_bras_ecartes_a', 1)
        yield from C.glisse(E, dx=5.0 * cote(X, E), dy=17.0, dur=6, courbe='out3')
        yield from C.frappe(X, E, 't_paume', pw=4, reaction='aucune', recup=3)
        WX, WY = -218.0, 96.0
        C.plan(4.3, (-140.0, 62.0, 230.0), cadre='corps', suit=False, note='Erzo vers le mur du fond')
        E.face = 1
        yield from C.vol(E, WX, WY, d=545.0, dur=20, arc=22.0, rot=-12.0, pose='hurt')
        C.choc_decor(WX, WY + 16.0, d=556.0, force=1.0, mur=True)
        yield 5
        yield from C.vol(E, WX, 0.0, d=508.0, dur=10, courbe='in', trainee=False, pose='hurt')
        C.prof = 508.0
        poussiere(WX, 1.0, d=508.0); C.son('chute', 0.8, at=WX)
        E.air = False; E.pose('tombe_assis_sonne', 4)
        C.prof = 0.0
        yield from C.retombe(X)
        garde(X); X.face = -1
        X.play('refuse_du_doigt', fps=8, loop='loop')                   # il agite le doigt
        C.plan(27.0, X, cadre='tete', dx=0.06 * X.face, pousse=0.04, note='Tango')
        mus(-4.0)
        n28 = F.bg(28, acteur=X, pos='bas')                             # « T'as besoin d'avoir les pieds au sol, hein ? »
        yield 22
        # la réplique continue : Erzo est déjà debout et revient en courant du fond de la cour (plan large)
        C.plan(4.6, (X.x - 88.0, 40.0, 100.0), cadre='corps', suit=False, note='Erzo revient du fond de la cour')
        C.prof = 508.0
        yield from C.releve(E)
        C.prof = 0.0
        E.face = 1; E.play('sprint', fps=22, loop='loop')
        yield from C.glisse(E, dx=(X.x - 70.0) - E.x, dd=-508.0, dur=max(20, n28 - 22 - 12), courbe='io', poussiere=True)
        mus(0.0)
        garde(E); face(E, X); X.pose('bras_croises')
        C.auto()
        # 29 : Erzo cogne, Tango pare des deux bras… et s'élève hors de portée ; un tir paré, le suivant éclate SOUS ses pieds
        yield from chaine(E, X, 'direct_gauche!', 'grand_direct_b!', 'coup_de_pied_avant!', pw_fin=2, pousse=6.0,
                          garde_v=[('bloque', 1), ('bloque', 2), ('bloque_croise', 1)])
        C._libere(X); X.air = True; X.look(E); X.pose('levitation_bras_ecartes')
        C.son('whoosh2', 0.5, at=X)
        yield from C.glisse(X, dx=cote(E, X) * 58.0, dy=74.0, dur=9, courbe='out3')
        garde(E); E.look(X)
        st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images' % ('Tango hors de portée', 143.4, (D.f - F0) / FPS,
                                                                                 reste(143.4)))
        k = 0
        while reste(143.4) > 22:
            if k % 3 == 0 and reste(143.4) > 62:                         # Erzo bondit : Tango s'écarte en flottant, sans se presser
                sg = cote(E, X)
                if abs(X.x + sg * 50.0) > 500.0: sg = -sg
                yield from saut_vide('bond_poing_leve', derive=(sg * 50.0, 10.0 if X.y < 80.0 else -10.0),
                                     pose='levitation_bras_ecartes')
            elif k % 3 == 1:                                             # un tir : paré
                yield from C.tir(X, E, pw=2, res='block', pose=('pointe_vers_le_bas', 2), tenue=4)
                yield from C.attendre(E, maxi=10)
            else:                                                        # un autre : Erzo s'efface d'un pas (2,5D)
                t = D.go(C.pas_de_cote(E, dd=30.0, dur=4, retour=5, attente=4))
                yield 3
                yield from C.tir(X, E, pw=2, res='whiff', pose=('pointe_vers_le_bas', 2), tenue=3)
                yield from D.join(t)
            k += 1
            E.look(X); X.look(E)
        garde(E); E.look(X)
        yield from jq(143.4, 3)
        yield from eruption()
        D.mark('en_l_air')

        # 30 : DANS LE CIEL. Erzo ne vole pas : c'est Tango qui le garde en l'air (paume, corps lancé, tirs) et l'attend chaque
        # fois à l'arrivée. Six temps bien séparés, lisibles de loin ; les coups forts tombent sur les accents de la musique.
        C.plan(4.2, E, X, cadre='corps', w=9.0, coupe=False, note='dans le ciel (plan large qui suit les deux)')
        # 1) la paume, à bout portant : il part de côté
        yield from C.rejoint(X, E, dur=7)
        yield from C.onde(X, E, pw=3, reaction='aucune', pose=('repousse', 1))
        sg = cote(X, E)
        yield from jette(E.x + sg * 110.0, E.y + 30.0, dur=12, arc=10.0, sg=sg)
        # 2) il reparaît de l'autre côté et le traverse de tout son corps : Erzo repart dans l'autre sens
        yield from corps_lance(E.x - sg * 120.0, E.y + 22.0)
        # 3) Erzo, en plein vol, frappe quand même : paré des deux bras ; la paume le renvoie
        yield from tp(E.x - cote(X, E) * 30.0, E.y, ('bloque_croise', 0))
        C._libere(E); E.air = True; E.rot = 0.0
        yield from C.frappe(E, X, 'grand_direct', pw=3, res='block', glisse=9999.0, pousse=0.0, recup=1, vite=1.2,
                            garde_v=('bloque_croise', 1))
        yield from C.frappe(X, E, 't_paume', pw=3, reaction='aucune', glisse=9999.0, recup=1)
        sg = cote(X, E)
        yield from jette(E.x + sg * 96.0, E.y - 24.0, dur=11, arc=6.0, sg=sg)
        # 4) trois tirs du doigt, de loin : deux éclatent sur ses gants, le troisième passe (147,63 s)
        C._libere(X); X.air = True; X.look(E); X.pose('pointe_du_doigt', 1)
        C._libere(E); E.air = True; E.rot = 0.0; E.look(X); C._pose(E, 'guard')
        st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images' % ('les trois tirs', 147.0, (D.f - F0) / FPS, reste(147.0)))
        tf = flotte(E, -12.0, max(8, reste(147.63)))
        yield from jq(147.63, 32)
        yield from C.tir(X, E, pw=2, res='block', pose=('pointe_du_doigt', 1), tenue=3, reaction='aucune')
        yield from jq(147.63, 22)
        yield from C.tir(X, E, pw=2, res='block', pose=('pointe_du_doigt', 1), tenue=3, reaction='aucune')
        yield from jq(147.63, 12)
        yield from C.tir(X, E, pw=2, res='block', pose=('pointe_du_doigt', 1), tenue=3, reaction='aucune')
        yield from jq(147.63, 2)
        st['log'].append('   @ %-22s visé %7.2f s -> %7.2f s' % ('tir 3', 147.63, (D.f + 2 - F0) / FPS))
        tf.alive = False
        yield from C.tir(X, E, pw=4, res='hit', pose=('pointe_du_doigt', 1), tenue=4, reaction='aucune', explose=0.45)
        sg = cote(X, E)
        yield from jette(E.x + sg * 60.0, E.y - 30.0, dur=10, arc=4.0, sg=sg)
        # 5) le corps lancé, encore, dans l'autre sens ; il tombe… Tango est déjà dessous, les bras levés (150,14 s)
        yield from corps_lance(E.x - sg * 110.0, E.y + 10.0)
        sg = -sg
        ex, ey = max(-470.0, min(470.0, E.x + sg * 30.0)), max(70.0, E.y - 66.0)
        st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images' % ('la chute', 149.7, (D.f - F0) / FPS, reste(149.7)))
        tj = D.go(jette(ex, ey, dur=max(8, reste(150.14) - 3), arc=6.0, sg=sg, courbe='in'))
        yield 3
        yield from tp(ex - sg * 8.0, ey - 42.0, ('power_up_bras_leves', 0))
        yield from D.join(tj)
        yield from jq(150.14, 2)
        st['log'].append('   @ %-22s visé %7.2f s -> %7.2f s' % ('paume dessous', 150.14, (D.f + 2 - F0) / FPS))
        yield from C.onde(X, E, pw=4, reaction='aucune', pose=('power_up_bras_leves', 0), portee=140.0)
        tj = D.go(jette(E.x + 26.0 * sg, E.y + 112.0, dur=18, arc=0.0, sg=sg, courbe='out3'))
        # 6) Tango tire encore (paré), puis monte l'achever de tout son corps… Erzo l'ATTRAPE au vol (c'est sa force),
        #    et le poing plongeant part à bout portant (152,65 s)
        yield 9
        X.look(E)
        yield from D.join(tj)
        C._libere(E); E.air = True; E.rot = 0.0; E.look(X); C._pose(E, 'guard')
        yield from C.tir(X, E, pw=2, res='block', pose=('pointe_du_doigt', 1), tenue=4, reaction='aucune')
        yield 3
        yield from C.tir(X, E, pw=2, res='block', pose=('pointe_du_doigt', 1), tenue=4, reaction='aucune')
        C._libere(X); X.air = True; X.look(E); X.pose('t_vol'); X.trail_n = 5; X.trail_alpha = 0.45; X.trail_step = 1
        C.son('dash', 0.8, at=X)
        yield from C.glisse(X, dx=(E.x - cote(X, E) * 21.0) - X.x, dy=(E.y - 2.0) - X.y, dur=9, courbe='in')
        X.trail_n = 0
        E.look(X); prend(E, SAISIE)                                     # attrapé
        C.son('garde', 0.8, at=E); C.effet('etincelles', (E.x + X.x) / 2, E.y + 20.0, 0.6, 'white', 0.0); R.coup(0.0, 0.3, 0.4)
        X.pose('touche', 0); X.jit = 0.6
        R.pulse(1.22, max(8, reste(152.65)))
        kp = pre(E, 'plongeon_poing_en_avant')
        st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images' % ('attrapé au vol', 152.3, (D.f - F0) / FPS, reste(152.3)))
        n = max(4, reste(152.65) - kp)
        for i in range(n):                                              # ils retombent ensemble, lentement
            E.y -= 0.8; X.y -= 0.8
            yield 1
        X.jit = 0.0
        yield from a_temps(152.65, E, X, 'plongeon_poing_en_avant', pw=4, reaction='aucune', recup=3)
        sg = cote(E, X)
        X.face = -sg
        tx = D.go(C.vol(X, max(-480.0, min(480.0, X.x + sg * 110.0)), max(60.0, X.y - 40.0), dur=12, arc=4.0, rot=10.0 * sg,
                        pose='hurt', courbe='out3'))
        te = flotte(E, -22.0, 40)
        yield from D.join(tx)
        # 6) la colère de Tango : la grosse boule, qui emporte Erzo jusqu'à la façade (154,6 s)
        MX, MY = -183.0, 222.0
        C._libere(X); X.rot = 0.0; X.air = True; X.look(E); X.pose('power_up_bras_leves', 0); X.flash(3, 0.8)
        C.effet('onde', X.x, X.y + 18.0, 0.8, 'green', 0.0); C.son('onde', 0.7, at=X); C.son('charge', 0.7, at=X)
        nb = max(10, reste(154.6) - 12 - 3)
        yield from grosse_boule(nb, (MX - 16.0, MY + 18.0, MD), 12)
        D.mark('mur')
        C.prof = MD

        # =========================================================================================== 10. le mur (154,6 – 166,2 s)
        # Erzo ne vole pas : il plante ses gants dans la brique et s'y déplace. Plan moyen qui tient le mur ET Tango devant.
        def griffe(y, f=0.8):
            C.effet('etincelles', MX + 9.0, y + 22.0, f, 'white', 180.0); C.effet('debris', MX + 9.0, y + 20.0, 0.5 * f)

        def plane(x, y, d=None, dur=10, arc=0.0, courbe='io', pose='levitation_bras_ecartes', trainee=0, face=None):
            """Tango se déplace en l'air (il ne reste jamais planté sur place)"""
            C._libere(X); X.air = True; X.rot = 0.0; X.jit = 0.0
            X.face = face if face else (1 if x > X.x else -1)
            prend(X, pose)
            X.trail_n = trainee; X.trail_alpha = 0.5; X.trail_step = 1
            yield from C.glisse(X, dx=x - X.x, dy=y - X.y, dd=(X.d if d is None else d) - X.d, dur=dur, courbe=courbe, arc=arc)
            X.trail_n = 0

        def bouge_mur(dy, dur=5):
            """Erzo se déplace le long du mur : il grimpe, ou se laisse glisser (étincelles)"""
            E.face = 1; E.rot = 0.0
            if dy > 0:
                E.play('grimpe', fps=24, loop='once')
                yield from C.glisse(E, dy=dy, dur=dur, courbe='io')
            else:
                E.pose('s_accroche_au_mur', 2)
                for i in range(dur):
                    if i % 2 == 0: griffe(E.y, 0.5)
                    E.y += dy / dur
                    yield 1
                C.son('craque', 0.5, at=MX)
            E.pose('s_accroche_au_mur', 2)

        def tir_mur(m, dy, pose=('pointe_du_doigt', 1)):
            """Tango tire sur Erzo accroché ; Erzo vient de bouger (dy) : c'est la brique qui éclate, à l'instant m"""
            yield from jq(m, 6)
            ye = E.y
            t = D.go(bouge_mur(dy, dur=5))
            yield 4
            X.face = 1
            yield from C.tir(X, None, pw=3, pose=pose, vers=(MX + 4.0, ye + 20.0), tenue=4)
            C.choc_decor(MX + 8.0, ye + 22.0, d=MD + 3.0, force=0.8, mur=True)
            yield from D.join(t)

        E.air = True; E.face = 1; E.rot = 0.0
        E.x, E.y, E.d = MX - 16.0, MY, MD
        E.play('s_accroche_au_mur', fps=16, loop='once')
        yield from C.glisse(E, dx=16.0, dur=3)
        griffe(MY); C.son('craque', 0.8, at=MX); R.coup(1.0, 0.0, 0.5)
        C._libere(X); X.d = MD
        C.plan(5.4, E, X, cadre='corps', w=5.0, note='le mur : Erzo accroché, Tango devant (plan large qui tient les deux)')
        yield from tp(MX - 118.0, MY + 30.0, ('repousse', 1))
        X.d = MD; X.face = 1
        yield 4

        # 1) deux boules : Erzo, accroché d'une main, les brise du poing
        def brise(x, y):
            C.effet('choc', x, y, 0.7, 'fire', 180.0, d=MD); C.effet('explosion', x, y, 0.22, 'green', 0.0, r=7.0, debris=0, d=MD)
            C.son('explosion1', 0.7, at=x); C.son('coup3', 0.8, at=x); R.coup(-1.0, 0.0, 0.4)
        for i in range(3):
            E.face = -1
            tb = D.go(boule(E.x - 20.0, E.y + 20.0, fin=brise, vit=19.0), 'fx')
            yield max(1, int((E.x - 20.0 - X.x) / 19.0) - 3)
            E.play('direct_rapide_b', fps=24, loop='once')
            yield from D.join(tb)
            yield 2
        E.face = 1; E.pose('s_accroche_au_mur', 2)
        st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images' % ('tirs sur le mur', 156.2, (D.f - F0) / FPS, reste(156.2)))
        # 2) trois tirs (156,4 / 157,2 / 158,0 s) : il grimpe, se laisse glisser, regrimpe ; la brique éclate là où il était
        yield from plane(MX - 108.0, E.y + 24.0, MD, dur=max(4, reste(156.4) - 8), arc=4.0, pose=('pointe_du_doigt', 1), face=1)
        yield from tir_mur(156.4, 28.0)
        yield from plane(MX - 96.0, E.y + 40.0, MD, dur=max(4, reste(157.2) - 8), arc=4.0, pose=('pointe_vers_le_bas', 2), face=1)
        yield from tir_mur(157.2, -30.0, pose=('pointe_vers_le_bas', 2))
        yield from plane(MX - 84.0, E.y + 8.0, MD, dur=max(4, reste(158.01) - 8), arc=4.0, pose=('pointe_du_doigt', 1), face=1)
        yield from tir_mur(158.01, 26.0)
        # … il vient le finir de près, la paume en avant : le direct d'Erzo (une seule main sur le mur) part le premier
        yield from plane(MX - 34.0, E.y + 2.0, MD, dur=8, pose=('repousse', 0), face=1, trainee=3)
        E.face = -1
        yield from C.frappe(E, X, 'grand_direct', pw=4, reaction='aucune', glisse=9999.0, recup=1, vite=1.3)
        X.face = 1
        t = D.go(C.vol(X, MX - 140.0, X.y + 22.0, d=MD, dur=10, arc=6.0, rot=-12.0, pose='hurt'))
        yield from C.glisse(E, dx=MX - E.x, dy=4.0, dur=4)
        E.face = 1; E.pose('s_accroche_au_mur', 2); griffe(E.y, 0.5)
        yield from D.join(t)
        C._libere(X); X.rot = 0.0; X.face = 1; X.pose('serre_les_poings', 0); X.flash(3, 0.8)
        C.effet('onde', X.x, X.y + 18.0, 0.7, 'green', 0.0, d=MD); C.son('onde', 0.6, at=X)
        st['log'].append('%-26s prévu %7.2f s, prêt à %7.2f s : %+4d images' % ('au-dessus de lui', 159.5, (D.f - F0) / FPS, reste(159.5)))
        # 3) (159,8 s) Tango surgit AU-DESSUS de lui, la main vers le bas : Erzo encaisse et laboure la brique
        yield from jq(159.8, 8)
        yield from tp(MX - 8.0, E.y + 44.0, ('pointe_vers_le_bas', 2))
        X.d = MD; X.face = 1
        yield from jq(159.8, 2)
        C.son('onde', 0.9, at=X); C.effet('onde', X.x + 6.0, X.y + 6.0, 0.9, 'green', 270.0, d=MD); R.coup(0.0, -0.6, 0.6)
        yield 2
        E.flash(3, 0.8); C.son('coup4', 0.9, at=E, coup=4)
        for i in range(9):                                               # il tient : ses gants ouvrent deux sillons dans le mur
            griffe(E.y, 0.7)
            E.y -= 6.5 * (1.0 - i / 10.0)
            yield 1
        C.son('craque', 0.8, at=MX); decor2.degat(D, MX + 30.0, 'fissure', 60.0, y=E.y + 40.0)
        # 4) (161,2 s) Tango prend tout son champ, se charge (aura, cri) ; Erzo remonte, main après main
        C.plan(4.4, E, X, cadre='corps', coupe=False, w=5.0, note='il prend du champ')
        t = D.go(plane(-385.0, MY + 40.0, 480.0, dur=max(8, reste(161.24) - 3), arc=12.0, face=-1, trainee=3))
        yield 6
        yield from bouge_mur(30.0, dur=8)
        yield from D.join(t)
        yield from jq(161.24)
        C._libere(X); X.face = 1; X.play('power_up_complet', fps=14, loop='once')
        aura_x = C.aura(X, 'green', dur=max(30, reste(164.09) + 30), niveau=1.3)
        C.effet('onde', X.x, X.y + 18.0, 1.0, 'green', 0.0, d=X.d); C.son('charge', 0.8, at=X); C.son('aura', 0.7, at=X)
        R.coup(0.0, 0.3, 0.5)
        yield 36
        X.play('cri_de_puissance', fps=8, loop='loop')
        k = 0
        while reste(164.09) > 13 + 11:                                   # le cri : une onde toutes les 9 images, la cour tremble
            if k % 9 == 0:
                C.effet('onde', X.x, X.y + 18.0, 1.3, 'green', 0.0, d=X.d); C.effet('eclair', X.x, X.y + 18.0, 0.9, 'green', 0.0, d=X.d)
                C.son('onde', 0.8, at=X); R.coup(0.0, 0.5, 0.7)
                if k == 0: D.flash(3, alpha=0.5)
            k += 1
            yield 1
        griffe(E.y, 0.5); C.son('craque', 0.5, at=MX)
        yield from bouge_mur(6.0, dur=5)                                 # il raffermit sa prise
        E.jit = 0.4
        yield from jq(164.09, 13)
        E.jit = 0.0
        # 5) (164,1 s) … et se lance de tout son corps : Erzo se laisse glisser, Tango s'écrase dans la brique
        C._libere(X); X.air = True; X.face = 1; X.pose('t_vol'); X.trail_n = 6; X.trail_alpha = 0.5; X.trail_step = 1
        C.son('dash', 0.9, at=X); C.effet('vent', 0, 0, 0.8, 'white', 0.0, dur=13)
        ye = E.y

        def glisse_bas():
            yield 7
            yield from bouge_mur(-33.0, dur=6)
        t = D.go(glisse_bas())
        yield from C.glisse(X, dx=(MX - 12.0) - X.x, dy=(ye + 6.0) - X.y, dd=MD - X.d, dur=13, courbe='in')
        X.trail_n = 0; X.pose('touche', 0)
        C.stop(aura_x, 4)
        C.choc_decor(MX + 8.0, ye + 26.0, d=MD + 3.0, force=1.0, mur=True)
        decor2.degat(D, MX + 30.0, 'fissure', 70.0, y=ye + 26.0)
        C.son('coup4', 1.0, at=X, coup=4)
        D.mark('plante')
        C.plan(6.0, E, X, cadre='corps', coupe=False, w=7.0, note='il s\'écrase dans la brique')
        yield from D.join(t)
        X.jit = 0.7
        yield 6
        # 31 : Erzo s'appuie sur le mur et le renvoie vers le haut : Tango traverse l'horloge
        yield from a_temps(165.0, E, X, 'uppercut_enflamme', pw=5, reaction='aucune', recup=3)
        X.jit = 0.0
        D.mark('appui')
        C.plan(5.2, (-90.0, 300.0, 552.0), cadre='corps', suit=False, note='vers l\'horloge')
        X.face = 1
        yield from C.vol(X, 0.0, 362.0, d=552.0, dur=13, arc=10.0, rot=12.0)
        D.mark('horloge')
        decor2.degat(D, 0.0, 'mur', 52.0, y=372.0)
        decor2.degat(D, 96.0, 'fissure', 80.0, y=338.0)
        C.effet('explosion', 0.0, 372.0, 1.0, 'white', 0.0, d=556.0)
        C.effet('debris', 0.0, 372.0, 1.3, d=556.0); C.effet('etincelles', 0.0, 372.0, 1.0, 'white', 90.0, d=556.0)
        C.son('explosion2', 1.0, at=0.0); C.son('debris', 0.8, at=0.0); R.coup(1.0, 0.6, 1.0)
        decor2.choc(D, 0.0, 372.0, 1.0, profondeur=556.0)
        D.flash(3, alpha=0.6)
        X.visible = False
        yield from jq(166.2)

        # =========================================================================================== 11. refrain 2 (166 – 185,8 s)
        C.plan('PR', E, cadre='corps', hc=150.0, note='Erzo se lâche')
        E.face = 1; E.play('lache_le_mur', fps=14, loop='once')
        mus(-4.0)
        F.bg(32, acteur=E, pos='cri')                                    # « ÇA, ÇA MARCHE AUSSI ! »
        yield 14
        # 33 : ils retombent dans la cour (plan large fixe : on les voit revenir du fond)
        C.plan(4.3, (-10.0, 70.0, 200.0), cadre='corps', suit=False, note='ils retombent dans la cour')
        X.visible = True; X.x, X.y, X.d = 20.0, 330.0, 540.0
        t = D.go(C.vol(X, 46.0, 0.0, d=0.0, dur=24, arc=20.0, rot=10.0, courbe='in'))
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
        # 34 : au corps à corps, Erzo est le plus fort ; Tango cherche la distance, Erzo la lui reprend chaque fois.
        # a) trois coups : parés des deux bras ; Tango reparaît dans son dos, la paume… et prend la ruade
        yield from chaine(E, X, 'direct_rapide_b!', 'grand_direct_b!', 'direct_gauche!', pw_fin=2, pousse=6.0,
                          garde_v=[('bloque', 1), ('bloque_croise', 1), ('bloque', 2)])
        yield from C.teleport(X, derriere=E, ecart=30.0, vide=2)
        X.pose('repousse', 0)
        yield from C.frappe(E, X, 'ruade', pw=4, reaction=envol(15.0, 4.6, 'pieds'), glisse=9999.0, recup=2, vite=1.25)
        E.look(X)
        # a2) Tango s'élève hors de portée : Erzo saute, l'attrape par la jambe et le rabat dans la cour
        yield from ancre('a2 il le rattrape')
        yield from p_rattrape()
        # b) Erzo ne le lâche pas : trois coups qui PORTENT
        yield from ancre('b trois coups qui portent')
        yield from chaine(E, X, 'grand_direct_b', 'coup_de_pied_avant', 'grand_direct', fin=envol(17.0, 5.0, 'pieds'), vite=1.2, pw_fin=4)
        # c) Tango recule en flottant et tire : un paré, un évité d'un pas de côté, et Erzo traverse le troisième en feu
        yield from ancre('c les tirs, la charge')
        C._libere(X); X.air = True; X.look(E); X.pose('levitation_bras_ecartes')
        tr = D.go(C.glisse(X, dx=cote(E, X) * 60.0, dy=26.0 - X.y, dur=28, courbe='io'))
        yield 4
        yield from C.tir(X, E, pw=2, res='block', pose=('pointe_du_doigt', 1), tenue=3)
        t = D.go(C.pas_de_cote(E, dd=30.0, dur=4, retour=5, attente=4))
        yield 3
        yield from C.tir(X, E, pw=2, res='whiff', pose=('pointe_du_doigt', 1), tenue=3)
        yield from D.join(t)
        tr.alive = False
        X.pose('pointe_du_doigt', 1)
        C._libere(E); E.look(X); E.play('charge_enflammee', fps=16, loop='once')
        yield 3
        yield from C.tir(X, E, pw=1, res='block', reaction='aucune', pose=('pointe_du_doigt', 1), tenue=2)
        X.y = max(C.sol, X.y)
        yield from C.glisse(X, dy=-X.y, dur=2)
        X.air = False
        yield from C.traverse(E, X, 'charge_enflammee', pw=4, reaction=envol(16.0, 5.4, 'sol'), vitesse=20.0, depasse=30.0, fps=16,
                              loop='once')
        garde(E); E.look(X)
        # d) l'onde de la paume : Erzo, les deux pieds au sol, ne recule que de trois pas… et repart
        yield from ancre('d l\'onde, tenue')
        if abs(X.x - E.x) > 84.0: yield from C._fonce(E, X, marge=70.0)
        garde(E); E.look(X)
        yield from C.onde(X, E, pw=2, reaction='aucune', pose=('repousse', 1), portee=120.0)
        C._libere(E); E.look(X); C._pose(E, 'guard')
        S.act(E, C._r_recul(E, cote(X, E), 44.0, 14, poussiere=True))
        # e) IL EST PARTOUT : devant, derrière, devant… Erzo se retourne chaque fois trop tard ; la paume dans le dos
        yield from ancre('e il est partout')
        for k in range(3):
            s0 = cote(E, X)
            yield from tp(E.x - s0 * 58.0, 0.0, 'bras_croises', vide=1)
            yield 3
            E.look(X); C._pose(E, 'guard')
            yield 2
        s0 = cote(E, X)
        yield from tp(E.x - s0 * 36.0, 0.0, ('repousse', 0), vide=1)
        yield from C.frappe(X, E, 't_paume', pw=3, reaction=recul(52.0, 12), glisse=9999.0, recup=2)
        # 35 : la glissade de Tango, cette fois Erzo l'attendait : jambe attrapée, soulevé, planté dans la cour
        yield from ancre('la glissade attrapée', 180.85 - 0.9)
        garde(E); E.look(X)
        yield from a_temps(180.85, X, E, 't_glissade', pw=2, res='block', recup=0, pousse=0.0, garde_v=SAISIE)
        fige(X, 't_glissade'); X.jit = 0.5; C.son('garde', 0.6, at=E)
        yield 5
        X.jit = 0.0
        D.mark('attrape')
        yield from C.frappe(E, X, 'grand_direct', pw=4, reaction=dict(kind='sol', glisse=30.0, releve=False), glisse=9999.0, recup=2)
        sx = cote(E, X)
        yield 5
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
        C.plan('PD', Point(blocs[0]), cadre='corps', w=14.0, garde=False, note='la corniche lâche')
        yield 8
        C.plan('PD', Ch, cadre='corps', pousse=0.05, note='Chann, dessous')
        Ch.pose('peur_mains_visage')
        yield 8
        yield from D.join(t_saut)
        # Erzo les voit (en plein bond, il tourne la tête) …
        E.face = 1; E.rot = 0.0; E.pose('saute_pour_attraper', 1)
        C.plan('PM', E, cadre='corps', dx=-0.08, pousse=0.10, note='Erzo les voit')
        yield from C.glisse(E, dy=5.0, dur=8, courbe='out3')
        # … et change la direction de son attaque : il traverse la cour (en profondeur) et pulvérise les débris
        C.plan(5.0, (40.0, 60.0, 260.0), cadre='corps', suit=False, note='il change de direction (plan large, en profondeur)')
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
        yield 3
        E.play('chute', fps=10, loop='loop')
        C.plan('PM', E, Ch, cadre='corps', hc=20.0, note='il retombe près de Chann')
        yield from C.glisse(E, dx=-16.0, dy=-E.y, dur=7, courbe='in')
        E.air = False; E.y = C.sol; E.play('atterrit', fps=16, loop='once')
        poussiere(E.x, 0.5)
        C.son('atterrit', 0.6, at=E)
        Ch.pose('assise')
        yield 4
        # 37 : Tango profite de l'ouverture : il surgit, lui attrape le bras, la paume dans le ventre…
        C._libere(X); X.air = False; X.y = C.sol; X.d = E.d; X.rot = 0.0
        X.warp(E.x - 38.0, C.sol); X.face = 1
        C.effet('teleport', X.x, X.y + 17.0, 0.8, 'green', 0.0); C.son('tp_in', 0.7, at=X)
        X.trail_n = 4; X.trail_alpha = 0.5; X.trail_step = 1
        E.face = 1; E.pose('garde_profil_b')
        X.pose('t_saisit')
        C.plan(7.0, E, X, cadre='corps', note='il lui attrape le bras')
        yield 3
        X.trail_n = 0
        yield from C.glisse(X, dx=(E.x - 21.0) - X.x, dur=4)
        E.jit = 0.5; C.son('garde', 0.7, at=E)
        E.look(X)
        kp = pre(X, 't_paume')
        if reste(184.25) - kp > 12:                                      # il tente de se dégager de l'autre main : arrêté net
            yield 3
            E.jit = 0.0
            yield from C.frappe(E, X, 'direct_rapide_b', pw=2, res='block', recup=1, pousse=0.0, glisse=9999.0, garde_v=('bloque', 1))
            C._libere(X); X.look(E); X.pose('t_saisit'); E.pose('garde_profil_b'); E.jit = 0.5
        yield from jq(184.25, kp)
        yield from C.frappe(X, E, 't_paume', pw=4, reaction='aucune', recup=1, glisse=9999.0)
        E.jit = 0.0; E.pose('douleur_encaisse')
        D.mark('ventre')
        # … l'onde le soulève ; Tango est déjà au-dessus, une boule au bout des bras…
        f_sol = T(COUPE)
        E.face = -1
        t = D.go(C.vol(E, E.x + 10.0, 60.0, dur=9, arc=0.0, rot=8.0, pose='hurt', courbe='out3'))
        C.effet('onde', E.x, C.sol, 0.8, sol=True); C.son('onde', 0.7, at=E)
        yield 4
        yield from C.teleport(X, x=E.x + 10.0, y=60.0 + 40.0, vide=2)
        X.d = E.d; X.face = 1; X.air = True; X.pose('power_up_bras_leves', 0)
        yield from D.join(t)
        tf = flotte(E, 4.0, 40)
        nb = max(4, f_sol - D.f - 7)
        bx, by = X.x, X.y + 46.0
        eb = C.effet('boule', bx, by, 0.9, 'green', 0.0, rayon=3.0, dur=600)
        eb = eb if isinstance(eb, list) else [eb]
        C.son('charge', 0.7, at=X)
        for i in range(nb):
            for q in eb: D.fx_set(q, x=bx, y=by, r=3.0 + 11.0 * (i / max(1.0, nb - 1.0)) ** 0.7)
            yield 1
        # … et l'abat : la boule l'écrase contre le béton ; la musique s'arrête NET sur le cratère
        tf.alive = False
        X.pose('pointe_vers_le_bas', 2); C.son('tir', 0.9, at=X)
        for i in range(1, 4):
            u = i / 3.0
            for q in eb: D.fx_set(q, x=bx + (E.x - bx) * u, y=by + (E.y + 22.0 - by) * u)
            yield 1
        C._libere(E); E.face = -1; E.flash(2, 0.8); C.son('coup4', 0.9, at=E, coup=4)
        n = max(1, f_sol - D.f)
        x0, y0 = E.x, E.y
        E.pose('touche', 0); E.air = True
        for i in range(1, n + 1):
            u = (i / float(n)) ** 2
            E.y = y0 + (C.sol - y0) * u
            for q in eb: D.fx_set(q, x=E.x, y=E.y + 22.0)
            yield 1
        C.stop(eb, 0)
        D.mark('coupe')
        # 38 : silence. On n'entend plus que la respiration d'Erzo.
        C._libere(E); E.air = False; E.y = C.sol; E.rot = 0.0; E.pose('ecrase_au_sol')
        poussiere(E.x - 10, 1.0, sens=-1); poussiere(E.x + 10, 1.0, sens=1)
        C.effet('explosion', E.x, C.sol + 8.0, 0.7, 'green', 90.0, r=20.0, debris=0)
        C.effet('debris', E.x, 3.0, 1.0); C.son('sol', 1.0, at=E); C.son('debris', 0.7, at=E); C.son('explosion2', 0.9, at=E)
        decor2.degat(D, E.x, 'cratere', 54.0, profondeur=E.d); decor2.choc(D, E.x, 0.0, 1.0, profondeur=E.d)
        R.coup(0.0, -1.0, 1.0); D.flash(2, alpha=0.5)
        yield 3
        C.plan('PD', E, cadre='sol', hc=170.0, pousse=0.03, w=3.0, note='Erzo, écrasé contre le béton')

        def descend():                                                   # Tango redescend se poser À CÔTÉ de lui (jamais dessus)
            yield 6
            C._libere(X); X.air = True; X.rot = 0.0; X.face = 1; X.pose('levitation_bras_ecartes')
            yield from C.glisse(X, dx=(E.x - 46.0) - X.x, dy=C.sol - X.y, dd=E.d - X.d, dur=26, courbe='io')
            X.air = False; X.y = C.sol; X.pose('neutre_profil'); X.face = 1
            poussiere(X.x, 0.3)
        t_d = D.go(descend())
        yield 30
        kit.sfx(D, 'voix/generique/essoufflement_homme_01', 0.9, at=E.x)
        C.plan('PR', E, cadre='sol', hc=14.0, dx=0.08, pousse=0.04, w=3.0, note='sa respiration')
        yield from D.join(t_d)
        yield 34
        C.plan('GP', X, cadre='tete', hc=26.0, dx=-0.06, pousse=0.05, w=3.0, note='Tango, au-dessus de lui')
        X.pose('sourire_carnassier')
        yield 30
        X.pose('lunettes_sur_les_yeux')
        yield 22
        X.pose('neutre_profil'); X.face = 1
        C.plan('PD', E, X, cadre='sol', hc=46.0, pousse=0.035, w=2.0, note='la cour, le silence')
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
    print('  [s29] durées naturelles : ' + ', '.join('%r: %.2f' % (n, d) for n, d in st['dn']))
    return D


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'apercu':
        # aperçu rapide : les N premières secondes seulement, dans out/film3/s29_apercu.mp4
        _s = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
        film3.run(lambda: build(duree=_s), 's29_apercu', workers=4, argv=[])
    else:
        film3.run(build, 's29', workers=4)
