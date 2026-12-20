"""Scène 29 — GO ERZO ! Erzo contre Tango (déguisé en Evan, puis lui-même) sur « The Reason Gods Can Die ».
Version 3 (retours de l'utilisateur) : sprites ENTIERS des planches (plus de membres découpés), léger étirement à la frappe,
combat RAPIDE (aucune pause entre les échanges : celui qui encaisse se rétablit sur ses pieds, l'autre est déjà sur lui),
jamais deux fois de suite le même échange, caméra qui suit les poings. Combat calé sur la musique
(carte : assets/music/film3/reason_gods_can_die.sections.json) ; moteur : engine/combat3.py.
  python3 -I scenes3/s29_go_erzo.py build | png f1 f2 … | (rien : rendu complet)"""
import os, sys, math, random, subprocess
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
FACONS = {'erzo': ['baisse', 'arriere'], 'evan2': ['saut', 'arriere', 'baisse'], 'tango': ['baisse', 'saut', 'arriere']}
BAISSE = {'erzo': ('accroupi_pret_a_bondir', 2), 'evan2': 'accroupi', 'tango': ('s_accroupit', 1)}
SAISIE = {'erzo': ('e_saisit', 1), 'tango': 't_saisit'}
# LA SUITE du dernier coup d'un échange, à tour de rôle (c'est elle qui ENCHAÎNE le combat) : voir fin2()
SUITES = {'evan2': ['meteore', 'derape', 'tech', 'ricochet', 'derape', 'pieds', 'tech', 'meteore', 'derape', 'ricochet'],
          'tango': ['ricochet', 'derape', 'meteore', 'tech', 'derape', 'meteore', 'pieds', 'ricochet'],
          'erzo': ['course', 'derape', 'tech', 'marteau', 'derape', 'course', 'pieds', 'tech', 'marteau']}
# images qu'il faut encore avoir devant soi ; place qu'il faut dans la cour (dans le sens du coup)
BESOIN = dict(derape=(0, 0.0), pieds=(0, 150.0), tech=(24, 170.0), meteore=(64, 150.0), ricochet=(66, 130.0),
              course=(52, 190.0), marteau=(60, 30.0))
LANCE_HAUT = {'evan2': 'uppercut_pied_montant', 'tango': 't_pied', 'erzo': 'uppercut_tournoyant'}
# échanges où celui qui vient de frapper attaque encore… et se fait contrer (après un rétablissement en plein vol)
CONTRES = ('evite', 'pare', 'saisie', 'perdu', 'mepris', 'cueille', 'devine', 'dessus')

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
    st = dict(mus=[(0, 0.0)], log=[], k=0, dern=[], uses={}, dur={}, lim=10 ** 9, suite=None, suites=[], force=None)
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

        def rien():
            return
            yield

        def envol_(vx, vy):
            return dict(kind='envol', vx=vx, vy=vy, releve=False)

        def ecarte(a, b, mini=26.0):
            """deux persos au sol l'un DANS l'autre : ils s'écartent (jamais de sprites superposés)"""
            if abs(a.y - b.y) > 10.0 or abs(a.d - b.d) > 4.0 or abs(b.x - a.x) >= mini: return
            sg = 1.0 if b.x >= a.x else -1.0
            k = (mini - abs(b.x - a.x)) / 2.0
            a.x = C._borne(a.x - sg * k); b.x = C._borne(b.x + sg * k)

        def lien(*qui, rush=True, maxi=3):
            """ENCHAÎNEMENT sans temps mort : celui qui vole encore se RÉTABLIT en l'air tout de suite, celui qui glisse a
            3 images pour finir ; s'ils sont loin l'un de l'autre, ils se FONCENT dessus tous les deux (personne n'attend)."""
            ts = [D.go(C.retablit(a, autre(a), dist=10.0, dur=5)) for a in qui if a.y > C.sol + 3.0]
            n = 0
            while n < maxi and any(not C.libre(a) for a in qui if a.y <= C.sol + 3.0):
                n += 1; yield 1
            for t in ts: yield from D.join(t)
            for a in qui:
                C._libere(a); a.rot = 0.0; a.jit = 0.0; a.sx = a.sy = 1.0; a.trail_n = 0
                if a.y <= C.sol + 3.0:
                    a.y = C.sol; a.air = False
            ecarte(E, X)
            if rush and len(qui) == 2 and abs(E.x - X.x) > 124.0 and E.y <= C.sol + 1.0 and X.y <= C.sol + 1.0:
                v = max(26.0, abs(E.x - X.x) / 11.0)
                R.meneur = qui[0]
                t = D.go(C._fonce(X, E, marge=40.0, vitesse=v))
                yield from C._fonce(E, X, marge=40.0, vitesse=v)
                yield from D.join(t)
                garde(E, X)
            for a in qui: a.look(autre(a))

        def releve_vite(P, G):
            """planté dans le sol : il JAILLIT du cratère dans la foulée (pas d'attente à terre)"""
            n = 0
            while n < 34 and P.y > C.sol + 0.5:
                n += 1; yield 1
            yield 4
            C._libere(P); P.y = C.sol; P.air = False; P.rot = 0.0; P.jit = 0.0
            sp = C._spec(P, 'getup'); nom = sp[0] if isinstance(sp, tuple) else sp
            P.look(G); P.play(nom, fps=24, loop='once')
            poussiere(P.x - 8, 0.5, sens=-1); poussiere(P.x + 8, 0.5, sens=1)
            yield max(3, int(round(len(P.sh.anim(nom)['frames']) * FPS / 24.0)))
            C._pose(P, 'guard', air=False); P.look(G)

        def devance(G, P, mv, vite=1.2, vide=1, haut=0.0):
            """DBZ : G DISPARAÎT et réapparaît là où P SERA quand son coup partira (il l'attend sur sa trajectoire, déjà armé)"""
            x1, y1 = P.x, P.y
            yield 1
            vx, vy = P.x - x1, P.y - y1
            n = vide + pre(G, mv, vite)
            sg = 1.0 if vx >= 0 else -1.0
            px = P.x + vx * n; py = max(C.sol, P.y + vy * n - 0.21 * n * n)
            yield from C.teleport(G, x=px + sg * (G.sh.hw + P.sh.hw + 4.0), y=py + haut, vide=vide)
            G.look(P)

        def s_tech(G, P):
            """P se RÉTABLIT en plein vol, plante ses pieds… et repart : c'est lui qui gagne l'échange suivant"""
            yield rnd.choice((4, 5, 6))
            C.effet('onde', P.x, P.y + P.mid, 0.5, 'white', 0.0); C.son('whoosh2', 0.5, at=P); P.flash(2, 0.6)
            t = D.go(C.retablit(P, G, dist=30.0, dur=6))
            if G.y > C.sol + 3.0: yield from C.retombe(G)                # G n'attend pas : il court déjà finir le travail
            C._libere(G); G.look(P)
            R.meneur = G                                                 # la caméra part avec celui qui court : l'autre entre dans le cadre
            yield from C._fonce(G, P, marge=40.0, vitesse=max(26.0, abs(P.x - G.x) / 6.0))
            yield from D.join(t)
            P.look(G)
            st['force'] = P

        def s_meteore(G, P):
            """il disparaît, l'attend sur sa trajectoire, l'envoie vers le ciel, réapparaît au-dessus et l'écrase dans le sol"""
            mv = LANCE_HAUT[G.char]
            yield 2
            yield from devance(G, P, mv)
            yield from C.frappe(G, P, mv, pw=3, recup=1, glisse=9999.0, vite=1.2,
                                reaction=dict(kind='haut', hauteur=rnd.uniform(50.0, 64.0), dx=5.0, montee=6, flotte=16))
            yield 4
            yield from C.teleport(G, au_dessus=P, ecart=30.0, vide=1)
            yield from C.frappe(G, P, COUPS[G.char]['smash'], pw=4, recup=2, glisse=9999.0,
                                reaction=dict(kind='bas', angle=rnd.choice((58.0, 70.0, 82.0)), vitesse=19.0, rebond=False, releve=False))
            t = D.go(C.retombe(G))
            yield from releve_vite(P, G)
            yield from D.join(t)

        def s_ricochet(G, P):
            """renvoyé d'un bord à l'autre : chaque fois qu'il part, l'autre est déjà de l'autre côté"""
            mv = tour((G.char, 'rico'), COUPS[G.char]['air'])
            yield 2
            yield from devance(G, P, mv)
            yield from C.frappe(G, P, mv, pw=3, recup=1, glisse=9999.0, vite=1.2, reaction=envol_(14.0, 4.2))
            yield 2
            mv = fort(G)
            yield from devance(G, P, mv, haut=6.0)
            yield from C.frappe(G, P, mv, pw=4, recup=2, glisse=9999.0, vite=1.1,
                                reaction=dict(kind='bas', angle=rnd.choice((28.0, 40.0)), vitesse=18.0, rebond=False, releve=False))
            t = D.go(C.retombe(G))
            yield from releve_vite(P, G)
            yield from D.join(t)

        def s_course(G, P):
            """Erzo ne vole pas : il le RATTRAPE en courant avant qu'il retombe, et le plante dans le sol d'un poing plongeant"""
            sg = cote(G, P)
            yield 2
            C._libere(G); G.look(P); G.y = C.sol; G.air = False
            C._joue(G, 'run', fps=28, loop='loop', air=False)
            G.trail_n = 5; G.trail_alpha = 0.45; G.trail_step = 1
            C.son('dash', 0.7, at=G); poussiere(G.x, 0.6, sens=-sg)
            k = 0
            while k < 16 and (P.x - G.x) * sg > 44.0:
                G.x = C._borne(G.x + sg * min(31.0, (P.x - G.x) * sg - 38.0))
                if k % 2 == 0: poussiere(G.x - sg * 6.0, 0.3, sens=-sg)
                k += 1
                yield 1
            G.trail_n = 0
            yield from C.frappe(G, P, 'plongeon_poing_en_avant', pw=4, recup=2, glisse=9999.0, vite=1.35,
                                reaction=dict(kind='bas', angle=rnd.choice((34.0, 46.0)), vitesse=17.0, rebond=False, releve=False))
            t = D.go(C.retombe(G))
            yield from releve_vite(P, G)
            yield from D.join(t)

        def s_marteau(G, P):
            """uppercut qui le décolle, un bond, et le poing vers le bas : planté dans la cour"""
            yield from C.frappe(G, P, LANCE_HAUT[G.char], pw=3, recup=1, glisse=9999.0, vite=1.25,
                                reaction=dict(kind='haut', hauteur=rnd.uniform(56.0, 68.0), dx=9.0, montee=6, flotte=16))
            yield from C.rejoint(G, P, dur=6, ecart=22.0)
            yield from C.frappe(G, P, 'e_pique', pw=4, recup=2, glisse=9999.0,
                                reaction=dict(kind='bas', angle=rnd.choice((62.0, 78.0)), vitesse=19.0, rebond=False, releve=False))
            t = D.go(C.retombe(G))
            yield from releve_vite(P, G)
            yield from D.join(t)

        def fin2(G, P, sauf=()):
            """LA SUITE du dernier coup d'un échange -> (réaction de P, ce que G fait ensuite). Jamais deux fois la même à la
            file ; une suite longue n'est choisie que s'il reste assez de musique et assez de cour devant P."""
            sg = cote(G, P)
            r = st['lim'] - D.f
            en_l_air = P.y > C.sol + 6.0
            nom = None
            for _ in range(len(SUITES[G.char])):
                c = tour((G.char, 'suite'), SUITES[G.char])
                besoin, place = BESOIN[c]
                if besoin > r or abs(P.x + sg * place) > 505.0 or c == st['suite'] or c in sauf: continue
                if en_l_air and c in ('derape', 'marteau'): continue
                nom = c; break
            if nom is None: nom = 'pieds' if (en_l_air or 'derape' in sauf or abs(P.x + sg * 150.0) < 505.0) else 'derape'
            st['suite'] = nom; st['suites'].append(nom)
            if nom == 'derape': return recul(), rien
            if nom == 'pieds': return pieds(), rien
            if nom == 'tech': return envol_(rnd.uniform(12.5, 14.5), rnd.uniform(4.8, 5.8)), (lambda: s_tech(G, P))
            if nom == 'meteore': return envol_(14.5, 6.6), (lambda: s_meteore(G, P))
            if nom == 'ricochet': return envol_(14.0, 6.0), (lambda: s_ricochet(G, P))
            if nom == 'course': return envol_(13.5, 6.4), (lambda: s_course(G, P))
            return dict(kind='recul', dist=10.0, dur=4), (lambda: s_marteau(G, P))

        def final(G, P, mv, pw=3, sauf=(), **kw):
            """le DERNIER coup d'un échange et sa suite"""
            r, apres = fin2(G, P, sauf)
            kw.setdefault('recup', 2)
            yield from K(G, P, mv, pw, reaction=r, **kw)
            yield from apres()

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
            yield from lien(E, X, rush=False)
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

        def comble(m, A, V, av=0, touche=False):
            """les dernières images avant un temps fort : A PRESSE V (coups parés, ou portés si touche=True) ; personne n'attend"""
            yield from lien(A, V)
            while reste(m) - av > 9:
                if abs(V.x - A.x) > 66.0 or abs(A.d - V.d) > 2.0:
                    C._aligne(A, V)
                    yield from C._fonce(A, V, marge=34.0)
                    A.look(V); C._pose(A, 'guard')
                    continue
                mv = vif(A)
                if pre(A, mv, 1.25) + 3 > reste(m) - av: break
                if touche: yield from K(A, V, mv, 1 + (rot.get('cmb', 0) % 2), pousse=5.0); rot['cmb'] = rot.get('cmb', 0) + 1
                else: yield from Bq(A, V, mv, pousse=3.0)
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
        # x_…(G, P) : G gagne l'échange, P le perd. Chacun dure une à deux secondes et s'ENCHAÎNE au suivant : le dernier coup a
        # une SUITE (fin2 : poursuite, coup en plein vol, écrasement, ou l'autre qui se rétablit et contre), jamais un simple envol.
        def tp_dos(G, P, ecart=None):
            """téléportation dans le DOS de P, qui ne glisse plus (jamais l'un dans l'autre)"""
            if P.y <= C.sol + 3.0 and not C.libre(P): C._libere(P)
            yield from C.teleport(G, derriere=P, ecart=ecart)

        def x_serie(G, P):                                               # deux ou trois coups vifs, un gros
            yield from lien(G, P)
            for i in range(rnd.choice((2, 2, 3))): yield from K(G, P, vif(G), 1 + (i % 2))
            yield from final(G, P, fort(G), vite=1.1)

        def x_pare(G, P):                                                # P attaque : paré, paré, renvoyé
            yield from lien(P, G)
            garde(G)
            for i in range(rnd.choice((1, 2))): yield from Bq(P, G, vif(P))
            r, apres = fin2(G, P)
            yield from C.renvoi(G, P, vif(P), fort(G), pw=3, reaction=r)
            yield from apres()

        def x_evite(G, P):                                               # P frappe fort : évité (jamais deux fois pareil), contré
            yield from lien(P, G)
            garde(G)
            yield from C.evite(G, P, fort(P), facon=tour((G.char, 'facon'), FACONS[G.char]), dist=36.0, pose=BAISSE[G.char], tenue=4)
            yield from final(G, P, fort(G), vite=1.15)

        def x_croise(G, P):                                              # ils foncent, se croisent : un seul coup porte
            yield from lien(G, P, rush=False)
            if abs(G.x - P.x) < 130.0:
                t = D.go(C.recule(P, 48.0, dur=4))
                yield from C.recule(G, 48.0, dur=4)
                yield from D.join(t)
            r, apres = fin2(G, P, sauf=('derape', 'marteau'))
            yield from C.croise(G, P, fort(G), fort(P), gagne=G, pw=3, reaction=r)
            yield from apres()

        def x_zigzag(G, P):                                              # ils se croisent une ou deux fois (étincelles) ; la dernière porte
            yield from lien(G, P, rush=False)
            if abs(G.x - P.x) < 120.0:
                t = D.go(C.recule(P, 44.0, dur=4))
                yield from C.recule(G, 44.0, dur=4)
                yield from D.join(t)
            for i in range(rnd.choice((1, 2))):
                yield from C.croise(G, P, vif(G), vif(P), gagne=None, pw=2, depasse=40.0)
            r, apres = fin2(G, P, sauf=('derape', 'marteau'))
            yield from C.croise(G, P, fort(G), fort(P), gagne=G, pw=3, reaction=r)
            yield from apres()

        def x_rafale(G, P):                                              # échange à toute vitesse, le dernier passe
            yield from lien(G, P)
            yield from C.rafale(G, P, dur=rnd.choice((18, 24, 30)), coupsA=COUPS[G.char]['vif'], coupsB=COUPS[P.char]['vif'])
            yield from final(G, P, fort(G), vite=1.1)

        def x_lance(G, P):                                               # envoyé en l'air, frappé là-haut, écrasé ou chassé
            yield from lien(G, P)
            yield from K(G, P, vif(G), 1)
            if G.char == 'tango': yield from eruption(G, P, rnd.uniform(74.0, 92.0))
            else: yield from C.lanceur(G, P, COUPS[G.char]['lance'], pw=3, hauteur=rnd.uniform(70.0, 90.0), flotte=40)
            for i in range(2):
                yield from K(G, P, aerien(G), 1 + i, reaction=dict(kind='flotte', dx=8.0, dy=5.0, tenue=30))
            if rnd.random() < 0.5:                                       # écrasé au sol, il se relève dans la foulée
                yield from C.frappe(G, P, COUPS[G.char]['smash'], pw=4, recup=2,
                                    reaction=dict(kind='bas', angle=60.0, vitesse=18.0, rebond=False, releve=False))
                t = D.go(C.retombe(G))
                yield from releve_vite(P, G)
                yield from D.join(t)
            else:                                                        # chassé à l'horizontale : il retombe sur ses pieds
                yield from K(G, P, aerien(G), 3, reaction=dict(kind='envol', vx=15.0, vy=1.0, fin='pieds'), recup=2, vite=1.1)
                yield from C.retombe(G)

        def x_pingpong(G, P):                                            # projeté, cueilli en plein vol
            yield from lien(G, P)
            yield from K(G, P, fort(G), 3, reaction=envol_(16.0, 5.5), vite=1.15, recup=1)
            yield 2
            if G is X:                                                   # déjà de l'autre côté : renvoyé d'où il vient
                mv = fort(G)
                yield from devance(G, P, mv)
                yield from K(G, P, mv, 3, reaction=pieds(15.0, 5.0), glisse=9999.0, recup=2, vite=1.2)
            else:                                                        # Erzo le rattrape en courant
                yield from s_course(G, P)

        def x_clash(G, P):                                               # poing contre poing ; G repart le premier
            yield from lien(G, P, rush=False)
            if abs(G.x - P.x) < 120.0:
                t = D.go(C.recule(P, 46.0, dur=4))
                yield from C.recule(G, 46.0, dur=4)
                yield from D.join(t)
            yield from C.clash(G, P, fort(G), fort(P), pw=4, ralenti=None, recul=24.0)
            yield from final(G, P, vif(G), vite=1.25)

        def x_traverse(G, P):                                            # il le traverse (boule, charge) : P décolle ; cueilli avant de retomber
            yield from lien(G, P, rush=False)
            if abs(G.x - P.x) < 84.0: yield from C.recule(G, 60.0, dur=4)
            yield from C.traverse(G, P, COUPS[G.char]['traverse'], pw=2, vitesse=22.0, depasse=44.0, fps=30,
                                  reaction=dict(kind='haut', hauteur=22.0, dx=6.0, montee=4, flotte=8))
            if G.y > C.sol + 1.0 or G.air:
                G.y = C.sol; G.air = False
            garde(G); G.look(P)
            yield from final(G, P, fort(G), vite=1.25, glisse=9999.0)

        def x_dos(G, P):                                                 # un coup sur la garde… et il est déjà dans son dos (téléportation)
            yield from lien(G, P)
            yield from Bq(G, P, vif(G), pousse=0.0)
            yield from tp_dos(G, P)
            yield from final(G, P, fort(G), glisse=9999.0)

        def x_saisie(G, P):                                              # poing attrapé, tour de manège, jeté
            yield from lien(P, G)
            garde(G)
            mv = vif(P)
            yield from C.frappe(P, G, mv, pw=1, res='block', recup=0, pousse=0.0, garde_v=SAISIE[G.char], vite=1.2)
            fige(P, mv); P.jit = 0.5
            C.son('garde', 0.6, at=G)
            C.plan('PR', G, cadre='corps', hc=20.0, w=12.0, coupe=False, note='il le tient')
            yield 3
            P.jit = 0.0
            yield from C.balance(G, P, tours=1.5, dur=18, rayon=26.0, pose_profil=SAISIE[G.char],
                                 lache=dict(vx=17.0, vy=5.0, fin='pieds'))
            C.auto(coupe=False)
            garde(G)

        def x_homing(G, P):                                              # homing attack : deux ou trois rebonds (le faux Evan seulement)
            yield from lien(G, P, rush=False)
            r, apres = fin2(G, P, sauf=('marteau',))
            yield from C.homing(G, P, n=rnd.choice((2, 3)), pw=2, fin=r)
            if apres is rien: yield from C.retombe(G)
            else: yield from apres()

        def x_ciel(G, P):                                                # il disparaît, tombe du ciel, rebondit
            yield from lien(G, P)
            if not C.libre(P): C._libere(P)
            yield from C.teleport(G, au_dessus=P, ecart=62.0)
            C.plan('PR', P, G, cadre='corps', hc=6.0, roll=3.0, libre=True, note='il tombe du ciel')
            yield from C.frappe(G, P, COUPS[G.char]['smash'], pw=4, reaction=recul(44.0), recup=1, glisse=9999.0)
            C._crash(P.x, 0.5, cratere=False)
            C.auto(coupe=False)
            yield from C.saut(G, x=G.x - cote(G, P) * 46.0, h=22.0, dur=8)
            garde(G)

        def x_fauche(G, P):                                              # fauché, cueilli avant de retomber
            yield from lien(G, P)
            tg = G.char == 'tango'
            yield from C.frappe(G, P, 't_glissade' if tg else 'balayette_glissee', pw=2, recup=1, vite=1.2,
                                reaction=dict(kind='haut', hauteur=30.0, dx=12.0, montee=5, flotte=12))
            yield from final(G, P, 't_revers' if tg else 'coup_de_pied_haut', glisse=9999.0)

        def x_brise(G, P):                                               # trois coups de plus en plus lourds : la garde cède
            yield from lien(G, P)
            garde(P)
            for i in range(3): yield from Bq(G, P, vif(G), pw=1 + i, pousse=5.0 + 3.0 * i)
            C.effet('etincelles', P.x, P.y + 20.0, 0.8, 'white', 90.0); C.son('craque', 0.6, at=P)
            C._libere(P); C._pose_touche(P, G); P.jit = 1.2
            yield 2
            P.jit = 0.0
            yield from final(G, P, fort(G), 4, glisse=9999.0, vite=1.0)

        def x_spin(G, P):                                                # spin dash : il charge sur place, part en boule, retombe en piqué
            yield from lien(G, P, rush=False)
            if abs(P.x - G.x) < 90.0: yield from C.recule(G, 70.0, dur=4)
            C._libere(G); G.look(P); G.play('spin_dash_charge', fps=30, loop='loop')
            C.son('charge', 0.5, at=G)
            for i in range(7):
                if i % 2 == 0: poussiere(G.x - G.face * 8, 0.4, sens=-G.face)
                yield 1
            yield from C.traverse(G, P, 'ball', pw=2, reaction=dict(kind='recul', dist=10, dur=4), vitesse=24.0, depasse=40.0, fps=30)
            yield from C.saut(G, x=P.x - cote(G, P) * 18.0, y=P.y + 50.0, h=10.0, dur=7, boule=True, atterrit=False)
            yield from K(G, P, 'coup_en_pique', 3, reaction=recul(42.0), glisse=9999.0, recup=2)
            yield from C.retombe(G)

        def x_perdu(G, P):                                               # P frappe là où il était ; le coup vient de derrière
            yield from lien(P, G)
            garde(G)
            if abs(P.x - G.x) > 58.0: yield from C._fonce(P, G, marge=22.0)
            mv = fort(P)
            t = D.go(C.frappe(P, G, mv, pw=2, res='whiff', glisse=9999.0, recup=4))
            yield max(1, pre(P, mv) - 2)
            yield from C.teleport(G, derriere=P)
            yield from final(G, P, fort(G), glisse=9999.0)
            yield from D.join(t)

        def x_mepris(G, P):                                              # Tango : deux ou trois esquives sans effort, une pichenette
            yield from lien(P, G)
            garde(G)
            for i in range(rnd.choice((2, 3))):
                yield from C.evite(G, P, vif(P), facon=tour('mepris', ['baisse', 'arriere', 'saut', 'baisse', 'arriere']), dist=30.0,
                                   pose=BAISSE['tango'], recup=1, vite=1.2, tenue=4)
            yield from K(G, P, 't_pointe', 3, reaction=recul(52.0), recup=2)

        # ---- ceux d'Erzo
        def x_seisme(G, P):                                              # les deux poings dans le sol : la cour se soulève sous l'autre
            yield from lien(G, P, rush=False)
            e = abs(P.x - G.x)
            if e > 120.0: yield from C._fonce(G, P, marge=64.0)
            elif e < 66.0: yield from C.recule(G, 76.0 - e, dur=4)
            s = cote(G, P)
            yield from C.saut(G, x=G.x + s * 10.0, h=30.0, dur=8, atterrit=False)
            G.air = False; G.y = C.sol
            G.play('reception_lourde_poings_au_sol', fps=18, loop='once')
            xs = G.x + s * 14.0
            C._crash(xs, 0.8, cratere=False)
            for i in range(1, 4):
                C.effet('debris', xs + s * 22.0 * i, C.sol + 2.0, 0.5, delay=2 * i); C.effet('poussiere', xs + s * 22.0 * i, C.sol, 0.7, delay=2 * i)
            decor2.degat(D, xs + s * 30.0, 'fissure', 50.0)
            yield 3
            if abs(P.x - G.x) < 140.0 and P.y < 6.0:
                C._libere(P); C._pose_touche(P, G)
                S.act(P, C._r_haut(P, s, hauteur=40.0, dx=10.0, montee=6, flotte=12))
            yield 4
            yield from final(G, P, 'coup_de_pied_avant', vite=1.2)

        def x_pousse(G, P):                                              # bulldozer : poussé à travers la cour, puis l'uppercut de feu
            yield from lien(G, P)
            garde(P)
            yield from Bq(G, P, 'direct_rapide_b', pousse=0.0)
            yield from C.pousse_loin(G, P, dist=rnd.uniform(90.0, 130.0), vitesse=10.0)
            yield from final(G, P, 'uppercut_enflamme', glisse=9999.0, sauf=('marteau',))

        def x_bond(G, P):                                                # bond explosif : l'uppercut décolle, le poing plongeant suit
            yield from lien(G, P)
            yield from C.frappe(G, P, 'bond_explosif_uppercut', pw=3, recup=1, vite=1.5,
                                reaction=dict(kind='haut', hauteur=70.0, dx=8.0, montee=7, flotte=30))
            yield from C.rejoint(G, P, dur=6)
            yield from K(G, P, 'plongeon_poing_en_avant', 3, reaction=dict(kind='envol', vx=15.0, vy=0.5, fin='pieds'), recup=2)
            yield from C.retombe(G)

        def x_cueille(G, P):                                             # homing attack : paré, paré… cueilli en plein vol
            yield from lien(P, G, rush=False)
            garde(G)
            for i in range(2):
                d = cote(P, G)
                yield from C.saut(P, x=G.x - d * 46.0, y=G.y + 44.0, h=14.0, dur=7, boule=True, atterrit=False)
                yield from C.frappe(P, G, 'homing_attack', pw=2, res='block', vite=1.35, recup=1, glisse=9999.0, pousse=5.0)
            d = cote(P, G)
            t = D.go(C.saut(P, x=G.x - d * 30.0, y=G.y + 30.0, h=18.0, dur=8, boule=True, atterrit=False))
            yield max(1, 8 - pre(G, 'uppercut_enflamme'))
            r, apres = fin2(G, P, sauf=('marteau',))
            yield from C.frappe(G, P, 'uppercut_enflamme', pw=4, reaction=r, glisse=9999.0, recup=2)
            yield from D.join(t)
            yield from apres()

        def x_devine(G, P):                                              # il apparaît devant, derrière : Erzo a deviné (ruade sans se retourner)
            yield from lien(P, G)
            garde(G)
            yield from C.teleport(P, devant=G)
            yield 2
            yield from C.teleport(P, derriere=G)
            r, apres = fin2(G, P, sauf=('marteau',))
            yield from C.frappe(G, P, 'ruade', pw=3, reaction=r, glisse=9999.0, recup=2, vite=1.3)
            yield from apres()

        def x_dessus(G, P):                                              # il tombe du ciel : paré au-dessus de la tête, le sol craque, renvoyé
            yield from lien(P, G)
            garde(G)
            s = cote(P, G)
            yield from C.saut(P, x=G.x - s * 24.0, y=62.0, h=20.0, dur=8, atterrit=False)
            C.plan('PR', G, P, cadre='corps', hc=6.0, roll=3.0, libre=True, note='il tombe du ciel')
            mv = COUPS[P.char]['smash'] if P.char != 'evan2' else 'pietinement_pique'
            yield from C.frappe(P, G, mv, pw=4, res='block', recup=0, pousse=0.0, glisse=9999.0)
            C._crash(G.x, 0.7)
            C.auto(coupe=False)
            yield 2
            yield from C.frappe(G, P, 'uppercut_enflamme', pw=4, reaction=pieds(15.0, 6.5), glisse=9999.0, recup=2)

        def x_pave(G, P):                                                # un pavé de la cour dans la figure… et Erzo derrière
            yield from lien(G, P, rush=False)
            if abs(P.x - G.x) < 90.0: yield from C.recule(G, 64.0, dur=4)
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
            yield from final(G, P, 'grand_direct')                                                 # … Erzo est derrière

        def change_cote(G, P):
            """G passe de l'autre côté de P avant d'attaquer (ramène le combat vers le milieu de la cour) ; jamais deux fois pareil"""
            yield from lien(G, rush=False)
            if not C.libre(P) and P.y <= C.sol + 3.0: C._libere(P)
            v = tour((G is X, 'cote'), ['tp', 'saut', 'tp'] if G is X else ['saut'])
            if v == 'tp': yield from C.teleport(G, derriere=P)
            else: yield from C.saut(G, x=P.x + cote(G, P) * 42.0, h=46.0, dur=9, boule=(G.char == 'evan2'))
            garde(G); G.look(P)

        TYPES = [
            dict(nom='serie', fn=x_serie, n=48, w=1.3), dict(nom='pare', fn=x_pare, n=52), dict(nom='evite', fn=x_evite, n=50),
            dict(nom='croise', fn=x_croise, n=54, maxi=4), dict(nom='rafale', fn=x_rafale, n=60),
            dict(nom='lance', fn=x_lance, n=100, g=('evan2', 'tango'), maxi=4),
            dict(nom='pingpong', fn=x_pingpong, n=70, maxi=4), dict(nom='clash', fn=x_clash, n=62, maxi=5),
            dict(nom='traverse', fn=x_traverse, n=58), dict(nom='dos', fn=x_dos, n=50, g=('evan2', 'tango')),
            dict(nom='saisie', fn=x_saisie, n=66, g=('erzo', 'tango')), dict(nom='homing', fn=x_homing, n=52, g=('evan2',), maxi=3),
            dict(nom='ciel', fn=x_ciel, n=44, g=('evan2', 'tango'), maxi=4), dict(nom='fauche', fn=x_fauche, n=42, g=('evan2', 'tango')),
            dict(nom='brise', fn=x_brise, n=56, maxi=5), dict(nom='spin', fn=x_spin, n=66, g=('evan2',), maxi=3),
            dict(nom='perdu', fn=x_perdu, n=46, g=('evan2', 'tango')), dict(nom='mepris', fn=x_mepris, n=74, g=('tango',)),
            dict(nom='seisme', fn=x_seisme, n=60, g=('erzo',), maxi=4), dict(nom='pousse', fn=x_pousse, n=54, g=('erzo',)),
            dict(nom='bond', fn=x_bond, n=64, g=('erzo',)), dict(nom='cueille', fn=x_cueille, n=54, g=('erzo',), p=('evan2',)),
            dict(nom='devine', fn=x_devine, n=56, g=('erzo',)), dict(nom='dessus', fn=x_dessus, n=48, g=('erzo',)),
            dict(nom='pave', fn=x_pave, n=52, g=('erzo',), maxi=2), dict(nom='zigzag', fn=x_zigzag, n=84, maxi=5),
        ]

        def libre(m, dom, types=None, marge=6):
            """ÉCHANGES LIBRES jusqu'à l'instant m de la musique : jamais deux fois de suite le même, jamais d'attente.
            dom = part des échanges gagnés par Tango (0..1), ou fonction du temps de la musique. Celui qui vient de se
            RÉTABLIR en plein vol (suite « tech ») gagne l'échange suivant : il contre."""
            st['lim'] = T(m) - marge
            while True:
                r = reste(m) - marge
                if r < 30: break
                p = dom(mt()) if callable(dom) else dom
                G, P = (X, E) if rnd.random() < p else (E, X)
                forces = None
                if st['force'] is not None and (callable(dom) or 0.0 < p < 1.0):
                    G = st['force']; P = autre(G); forces = CONTRES
                st['force'] = None
                choix = None
                for (g, pp) in ((G, P), (P, G)):
                    for recents in (7, 4, 1, 0):
                        cands = [t for t in TYPES if (types is None or t['nom'] in types) and t['n'] <= r
                                 and ('g' not in t or g.char in t['g']) and ('p' not in t or pp.char in t['p'])
                                 and (recents == 0 or t['nom'] not in st['dern'][-recents:])
                                 and st['uses'].get(t['nom'], 0) < t.get('maxi', 6)]
                        if forces and g is G:
                            cf = [t for t in cands if t['nom'] in forces]
                            if cf: cands = cf
                        if cands: break
                    if cands:
                        choix = (g, pp, rnd.choices(cands, weights=[t.get('w', 1.0) for t in cands])[0]); break
                    if callable(dom) or 0.0 < p < 1.0: continue          # sinon l'autre ne doit pas gagner ici
                    break
                if choix is None: break
                G, P, t = choix
                st['k'] += 1
                C.auto(coupe=(st['k'] % 3 == 0))
                f0 = D.f; ns = len(st['suites'])
                if abs(P.x) > 250.0 and abs(G.x) < abs(P.x) and G.x * P.x > 0:      # il le pousserait vers le bord : il change de côté
                    yield from change_cote(G, P)
                yield from t['fn'](G, P)
                n = D.f - f0
                st['dern'].append(t['nom']); st['uses'][t['nom']] = st['uses'].get(t['nom'], 0) + 1
                st['dur'][t['nom']] = max(st['dur'].get(t['nom'], 0), n)
                st['log'].append(('%-9s %-5s %s' % (t['nom'], G.char, '+'.join(st['suites'][ns:])), round((f0 - F0) / FPS, 2), f0, n))
            st['lim'] = 10 ** 9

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
        yield from C.recule(X, 34.0, dur=5)
        X.look(E)                                                       # 10 : il souffle sur ses doigts (bref)
        C.plan('GP', X, dx=0.08 * X.face, pousse=0.08, note='il souffle sur ses doigts')
        X.play('souffle_sur_doigts', fps=20, loop='once')
        yield 14
        # 11 : « Allez, viens ! » : dit en reprenant sa garde, la réplique court sur la reprise du combat
        C._libere(E); E.look(X); E.rot = 0.0
        C.plan('PR', E, hc=9.0, dx=-0.12 * E.face, pousse=0.07, note='Erzo : allez, viens')
        E.play('poings_entrechoques', fps=18, loop='once')
        mus(-3.0)
        F.bg(11, pos='haut')
        yield 13
        mus(0.0, rampe=30)
        garde(E, X); face(E, X)
        C.auto()
        D.mark('couplet1')

        # =========================================================================================== 2. couplet 1 (8 – 67 s)
        # 12 : le faux Evan multiplie les attaques, trop vite ; Erzo encaisse, se rétablit… et le lit de mieux en mieux
        kx = pre(X, 'coup_de_poing_fort'); ke = pre(E, 'grand_direct')
        f_dash = T(69.8) - (ke + 8 + kx + 5)                            # image où il doit s'élancer pour le direct de 69,8 s
        m_rep = (f_dash - 36 - F0) / FPS
        yield from libre(m_rep, lambda t: 0.82 - 0.32 * min(1.0, max(0.0, (t - 10.0) / 50.0)))
        yield from comble(m_rep, X, E)
        D.mark('fin_couplet1')

        # =========================================================================================== 3. la suite d'Evan (67 – 69,8 s)
        yield from replace(-62.0, 46.0, dur=7)
        C.plan('PM', E, X, note='il prend du champ : la suite d\'Evan')
        yield from C.saut(X, h=13.0, dur=8)                             # 13 : petit saut
        garde(X)
        C.plan('TGP', (X.x, 4.0, 0.0), cadre='corps', dur=7, note='son pied')      # 14 : Erzo reconnaît le mouvement du pied
        poussiere(X.x + 4 * X.face, 0.3)
        yield 7
        C.plan('TGP', E, cadre='tete', dur=8, dx=-0.06 * E.face, note='Erzo l\'a vu')
        yield 4
        E.pose('arme_le_poing')                                         # il arme son poing AVANT que l'autre démarre
        yield 4
        C.plan('PM', E, X, hc=10.0, pousse=0.06, note='le direct')
        yield from C.jusqua(f_dash)
        # accélération + direct au visage : il arrive sur Erzo, qui n'a pas bougé d'un pouce
        yield from C._fonce(X, E, marge=44.0)
        yield from C.frappe(X, E, 'coup_de_poing_fort', pw=3, res='block', glisse=9999.0, pousse=0.0, recup=0, garde_v='arme_le_poing')
        fige(X, 'coup_de_poing_fort')                                   # 15 : il absorbe, les deux pieds au sol
        poussiere(E.x - 6 * E.face, 0.5, sens=-E.face)
        C.plan('PR', E, X, cadre='corps', roll=-3.0, pousse=0.08, note='il absorbe')
        yield from a_temps(69.8, E, X, 'grand_direct', pw=5, reaction='aucune', recup=5, plan=None)      # … et renvoie tout dans le ventre
        D.mark('renvoi')
        # 16 : à travers les bancs, jusqu'au mur
        C.plan('PM', X, cadre='corps', w=15.0, note='à travers les bancs')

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
        yield 9
        # il jaillit des gravats en boule, du fond de la cour (2,5D)
        C.plan('PM', (MUR[0], 14.0, 508.0), cadre='corps', pousse=0.06, note='les gravats bougent')
        C._libere(X); X.air = False; X.y = C.sol; X.face = 1; X.rot = 0.0
        X.play('spin_dash_charge', fps=30, loop='loop')
        C.son('charge', 0.5, at=X)
        for i in range(7):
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
        garde(E)
        yield from comble(77.5, X, E, av=pre(X, 'coup_de_pied_haut') + 5)
        yield from jq(77.5, pre(X, 'coup_de_pied_haut') + 4)
        yield from C.frappe(X, E, 'coup_de_pied_haut', pw=3, res='block', recup=0, pousse=0.0, garde_v=SAISIE['erzo'])
        fige(X, 'coup_de_pied_haut')
        C.plan('PR', E, X, cadre='corps', roll=3.0, pousse=0.10, note='il tient sa jambe')
        X.jit = 0.6; C.son('garde', 0.6, at=E)
        yield from jq(77.5)
        # … il le fait tourner autour de lui, de plus en plus vite, et le lâche sur le premier temps du refrain
        X.jit = 0.0
        C.plan('PR', E, cadre='corps', hc=18.0, w=12.0, coupe=False, note='il le fait tourner')
        yield from C.balance(E, X, tours=2.5, dur=max(20, reste(79.0)), rayon=27.0, pose_profil=SAISIE['erzo'],
                             lache=dict(vx=17.0, vy=7.0, releve=False))
        D.mark('refrain1')

        # =========================================================================================== 5. refrain 1 (79 – 108,4 s)
        # 20 : Erzo mène. Il le rattrape en plein vol, et ne le lâche plus.
        C.auto()
        yield from s_course(E, X)                                        # rattrapé à la course, planté dans la cour
        yield from libre(104.0, 0.16)
        yield from comble(104.49, E, X, av=pre(E, 'uppercut_tournoyant'), touche=True)
        # uppercut : décollé. Erzo ne vole pas : il reste au sol et CUEILLE ce qui retombe, le rattrape à la course, le plante.
        yield from a_temps(104.49, E, X, 'uppercut_tournoyant', pw=4, recup=2,
                           reaction=dict(kind='haut', hauteur=66.0, dx=10.0, montee=7, flotte=6))
        D.mark('ciel')
        C._libere(E); E.y = C.sol; E.air = False; garde(E); E.look(X)
        n = 0
        while n < 30 and not (n > 9 and X.y < 46.0):
            n += 1; yield 1
        yield from K(E, X, 'coup_de_pied_avant', 3, reaction=envol_(14.0, 5.2), glisse=9999.0, recup=1, vite=1.2)
        yield from s_course(E, X)
        if reste(107.72) > 40: yield from C.rafale(E, X, dur=16, coupsA=COUPS['erzo']['vif'], coupsB=COUPS['evan2']['vif'])
        yield from comble(107.72, E, X, av=pre(E, 'uppercut_enflamme'), touche=True)
        # l'uppercut de feu l'envoie au-dessus des toits ; UN bond, et le poing vers le bas sur le temps fort
        yield from a_temps(107.72, E, X, 'uppercut_enflamme', pw=4, recup=1,
                           reaction=dict(kind='haut', hauteur=112.0, dx=6.0, montee=8, flotte=40))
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
            yield from comble(m, X, E, av=pre(E, mv) + 1)                # il frappe n'importe comment : paré…
            yield from a_temps(m, E, X, mv, pw=3, reaction='aucune', recup=2)      # … et tout lui revient, sur les temps
            yield from fissure(2, 2, 3, pas=4.0)
            montre('evan2', 'blesse_debout')
        # … le masque tombe (gros plan) ; le quatrième coup, Tango l'arrête de la paume
        ke = pre(E, 'grand_direct')
        garde(E); E.look(X)
        C.plan('GP', X, cadre='tete', dx=0.05, pousse=0.10, roll=4.0, note='le masque tombe')
        while reste(127.6) > ke + 12: yield from fissure(1, 2, 3)
        montre('evan2', 'blesse_debout')
        C.auto()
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
        yield from libre(143.2, 0.88)
        yield from comble(143.4, X, E, touche=True)
        # 29 : le sol explose sous Erzo : envoyé plus haut que les toits
        yield from lien(X, E, rush=False)
        yield from eruption(X, E, 132.0, flotte=130)
        D.mark('en_l_air')
        # 30 : DANS LE CIEL. Erzo ne vole pas : Tango le renvoie d'un point à l'autre et l'attend chaque fois à l'arrivée ;
        # Erzo pare, rend des coups, se sert des murs. Jamais deux fois le même enchaînement ; impacts forts sur les accents.
        E.sh.add_anim('e_pied_saute', ['r18_15', 'r18_16', 'r18_17'], fps=14, contact=1)
        C.plan('PM', E, cadre='corps', w=14.0, libre=True, note='dans le ciel')

        def eclate(x, y, f=0.6):
            C.choc_decor(x, y, d=556.0, force=f, mur=True)
            C.effet('explosion', x - 4.0, y, 0.25, 'green', 0.0, r=9.0, debris=0); C.son('explosion1', 0.7, at=x)

        def boule(tx, ty, fin=None, vit=17.0, r=5.0):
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
            (fin or eclate)(tx, ty)

        def expedie(vers, dur=10, arc=8.0, rot=10.0, devant=34.0, haut=2.0, suit=True):
            """Erzo part vers `vers` (x, y, d) ; Tango disparaît et l'attend à l'arrivée (déjà là quand Erzo arrive)"""
            vx, vy, vd = vers
            sg = 1.0 if vx >= E.x else -1.0
            E.face = -int(sg)
            t = D.go(C.vol(E, vx, vy, d=vd, dur=dur, arc=arc, rot=rot * sg, pose='hurt'))
            R.meneur = E
            if suit:
                yield 3
                C.prof = vd
                yield from C.teleport(X, x=vx + sg * devant, y=vy + haut, vide=2)
                X.d = vd; X.look(E)
            yield from D.join(t)
            C.prof = vd

        def tombe(dy, dx=0.0, dur=12):
            """il retombe (il ne vole pas)"""
            C._libere(E); E.air = True; E.rot = 0.0; E.play('chute', fps=10, loop='loop')
            return D.go(C.glisse(E, dx=dx, dy=-dy, dur=dur, courbe='in'))

        def coup_ciel(mv, pw=3, **kw):
            kw.setdefault('reaction', 'aucune'); kw.setdefault('recup', 1); kw.setdefault('vite', 1.2)
            yield from C.frappe(X, E, mv, pw=pw, glisse=9999.0, **kw)

        def presse(m, mv, coups=('t_direct', 't_pied', 't_pointe')):
            """jusqu'à l'accent m : Tango presse Erzo, qui pare en plein ciel (jamais d'attente figée avant le coup synchronisé)"""
            k = 0
            while reste(m) - pre(X, mv) > 8:
                garde(E); E.look(X); X.look(E)
                yield from coup_ciel(coups[k % len(coups)], res='block', pousse=3.0, vite=1.5, recup=0)
                k += 1

        x0 = E.x; s0 = 1.0 if x0 < 0 else -1.0                           # on part vers le milieu de la cour
        # a) deux renvois : chaque fois qu'il part, l'autre est déjà de l'autre côté
        yield from coup_ciel('t_direct')
        yield from expedie((x0 + s0 * 96.0, 168.0, 0.0), dur=9)
        yield from coup_ciel('t_pied')
        yield from expedie((x0 + s0 * 30.0, 214.0, 0.0), dur=9)
        # b) le troisième, Erzo le PARE en plein ciel et répond : Tango recule, surpris
        garde(E); E.look(X)
        yield from coup_ciel('t_revers', res='block', pousse=0.0)
        yield from C.frappe(E, X, 'grand_direct', pw=3, glisse=9999.0, recup=2, vite=1.3,
                            reaction=dict(kind='flotte', dx=26.0, dy=6.0, dur=6, tenue=60))
        # c) … mais lui retombe : Tango l'attend plus bas, le relance, et le martèle en le poussant à travers le ciel
        t = tombe(60.0, dx=s0 * 8.0, dur=12)
        yield 6
        yield from C.teleport(X, x=E.x + s0 * 8.0 - s0 * 34.0, y=E.y - 28.0, vide=2)
        X.look(E)
        yield from D.join(t)
        yield from coup_ciel('t_paume')
        yield from expedie((E.x + s0 * 44.0, 226.0, 0.0), dur=9, arc=4.0)
        for i, mv in enumerate(('t_pointe', 't_direct', 't_pied')):
            yield from coup_ciel(mv, pw=1 + (i % 2), vite=1.5, recup=0, reaction=dict(kind='flotte', dx=13.0, dy=4.0 - 4.0 * i, dur=4, tenue=40))
        # d) il l'attrape au vol, le fait tourner, et le lance vers la façade sur l'accent
        n = reste(147.63) - pre(X, 't_revers') - 2
        if n >= 12:
            C._libere(E); X.look(E); X.pose('t_saisit'); C.son('garde', 0.6, at=X)
            C.plan('PR', X, cadre='corps', w=13.0, coupe=False, note='il le fait tourner dans le ciel')
            yield from C.balance(X, E, tours=max(1, int(round(n / 14.0))), dur=n, rayon=25.0, pose_profil='t_saisit', haut=4.0,
                                 lache=dict(vx=1.5, vy=1.5, releve=False))
            C.plan('PM', E, cadre='corps', w=14.0, coupe=False, libre=True, note='dans le ciel')
        yield from a_temps(147.63, X, E, 't_revers', pw=4, reaction='aucune', recup=2)
        # ---- la façade : Erzo s'y écrase… et s'en sert
        W1 = (236.0, 206.0, 546.0)
        C.plan('PM', E, cadre='corps', w=15.0, libre=True, note='vers la façade')
        E.face = -1

        def suit_vol(x, y, d, dur, attente=4):
            yield attente
            C._libere(X); X.air = True; X.face = 1 if x > X.x else -1; X.pose('t_vol')
            X.trail_n = 5; X.trail_alpha = 0.5; X.trail_step = 1
            C.son('dash', 0.6, at=X)
            yield from C.glisse(X, dx=x - X.x, dy=y - X.y, dd=d - X.d, dur=dur, courbe='io')
            X.trail_n = 0
        t = D.go(suit_vol(W1[0] - 74.0, W1[1] + 6.0, W1[2], 11))
        yield from C.vol(E, W1[0], W1[1], d=W1[2], dur=13, arc=12.0, rot=12.0, pose='hurt')
        C.prof = W1[2]
        C.choc_decor(W1[0], W1[1] + 18.0, d=556.0, force=0.9, mur=True)
        E.jit = 0.8
        yield from D.join(t)
        X.look(E)
        # Tango fond sur lui : Erzo se laisse glisser le long du mur, le poing finit dans la brique
        C.plan('PR', E, X, cadre='corps', w=13.0, coupe=False, note='contre la façade')
        C._libere(X); X.pose('t_dash'); X.trail_n = 4; X.trail_alpha = 0.5; X.trail_step = 1
        C.son('dash', 0.7, at=X)
        ye = E.y
        t = D.go(C.glisse(X, dx=(W1[0] - 13.0) - X.x, dy=(ye + 4.0) - X.y, dur=7, courbe='in'))
        yield 3
        E.jit = 0.0; E.face = -1; E.pose('s_accroche_au_mur', 2)
        for i in range(4):
            C.effet('etincelles', W1[0] + 4.0, E.y + 24.0, 0.5, 'white', 180.0)
            E.y -= 8.0
            yield 1
        yield from D.join(t)
        X.trail_n = 0; X.pose('t_direct', 2)
        C.choc_decor(W1[0] + 2.0, ye + 22.0, d=556.0, force=0.8, mur=True); C.son('coup4', 0.9, at=X, coup=4)
        X.jit = 0.7
        yield 3
        X.jit = 0.0
        # … d'en dessous : l'uppercut de feu, puis il se propulse du mur (coup de pied sauté)
        yield from C.frappe(E, X, 'uppercut_enflamme', pw=4, reaction='aucune', glisse=9999.0, recup=1, vite=1.25)
        X.face = 1
        t = D.go(C.vol(X, X.x - 26.0, X.y + 26.0, dur=7, arc=4.0, rot=-10.0, pose='hurt'))
        yield 4
        yield from C.frappe(E, X, 'e_pied_saute', pw=3, reaction='aucune', glisse=9999.0, recup=1, vite=1.3)
        C._libere(X); X.face = 1
        C.plan('PD', E, X, cadre='corps', w=16.0, coupe=False, note='il le repousse du mur')
        t = D.go(C.vol(X, X.x - 48.0, X.y + 4.0, dur=8, arc=5.0, rot=-12.0, pose='hurt'))
        # … et retombe : plus rien sous les pieds
        t2 = tombe(44.0, dx=-16.0, dur=12)
        yield from D.join(t)
        # Tango se reprend d'un coup, plonge, le cueille de côté
        C._libere(X); X.rot = 0.0; X.look(E); X.pose('colere_poings'); X.flash(3, 0.8)
        C.effet('onde', X.x, X.y + 18.0, 0.7, 'green', 0.0); C.son('onde', 0.6, at=X)
        yield 4
        yield from D.join(t2)
        yield from C.teleport(X, x=E.x - 34.0, y=E.y + 2.0, vide=1)
        X.look(E)
        C.plan('PM', E, cadre='corps', w=16.0, coupe=False, libre=True, note='il le cueille')
        k = 0
        while reste(150.14) > pre(X, 't_paume') + 22:
            yield from coup_ciel(('t_pointe', 't_revers', 't_pied')[k % 3], pw=1 + (k % 2), vite=1.35,
                                 reaction=dict(kind='flotte', dx=9.0, dy=5.0 - 5.0 * (k % 2), dur=4, tenue=60))
            k += 1
        yield from presse(150.14, 't_paume', coups=('t_direct', 't_pointe'))
        yield from a_temps(150.14, X, E, 't_paume', pw=4, reaction='aucune', recup=2)
        # ---- à travers la cour (vers la caméra) : Tango le martèle en vol ; Erzo commence à le LIRE
        C.plan('PM', E, cadre='corps', w=24.0, note='à travers la cour')
        yield from expedie((-150.0, 150.0, 300.0), dur=15, arc=14.0, rot=12.0)
        C.plan('PM', E, cadre='corps', w=14.0, coupe=False, libre=True, note='à travers la cour')
        for i, mv in enumerate(('t_direct', 't_pied', 't_revers')):
            yield from coup_ciel(mv, pw=1 + (i % 2), vite=1.5, recup=0, reaction=dict(kind='flotte', dx=12.0, dy=3.0, dur=4, tenue=60))
        garde(E); E.look(X)
        for mv in ('t_pointe', 't_direct'):                              # paré, paré
            yield from coup_ciel(mv, res='block', pousse=4.0, vite=1.4)
        yield from C.teleport(X, derriere=E, vide=1)                     # dans son dos… Erzo s'est déjà retourné
        E.look(X); garde(E)
        yield from coup_ciel('t_paume', res='block', pousse=0.0)
        t = D.go(C.frappe(E, X, 'direct_rapide_b', pw=2, res='whiff', glisse=9999.0, recup=3, vite=1.3))      # sa riposte fend l'air
        yield 2
        sgx = 1.0 if X.x >= E.x else -1.0
        yield from C.teleport(X, x=E.x + sgx * 64.0, y=E.y + 20.0, vide=1)
        X.look(E); X.pose('t_nargue')
        yield from D.join(t)
        # … et le mitraille de loin : Erzo pare chaque boule (elles éclatent sur ses gants, il recule)
        C.plan('PM', E, X, cadre='corps', w=14.0, coupe=False, note='la salve, en plein ciel')
        garde(E); E.look(X); X.pose('repousse', 1)

        def sur_garde(x, y):
            C.effet('choc', x, y, 0.45, 'green', 0.0 if sgx < 0 else 180.0); C.effet('explosion', x, y, 0.2, 'green', 0.0, r=6.0, debris=0)
            C.son('explosion1', 0.6, at=x); C.son('garde', 0.6, at=x); R.coup(-sgx, 0.0, 0.3)
            E.flash(2, 0.6); E.x -= sgx * 4.0; E.y -= 3.0
        while reste(152.65) - pre(X, 't_pied') > 14:
            tb = D.go(boule(E.x + sgx * 11.0, E.y + 19.0, fin=sur_garde, vit=20.0), 'fx')
            yield 5
        yield max(1, reste(152.65) - pre(X, 't_pied') - 5)
        yield from C.teleport(X, x=E.x - sgx * 30.0, y=E.y - 6.0, vide=1)
        X.look(E)
        yield from a_temps(152.65, X, E, 't_pied', pw=4, reaction='aucune', recup=2)
        # ---- tout en haut : il le tient à bout de bras… Erzo lui met son poing dans la figure
        C.plan('PM', E, cadre='corps', w=24.0, note='tout en haut')
        yield from expedie((40.0, 250.0, 250.0), dur=15, arc=6.0, rot=-10.0, devant=26.0, haut=0.0)
        X.look(E); X.pose('t_saisit'); C.son('garde', 0.6, at=X)
        C.plan('PR', X, E, cadre='corps', roll=-3.0, pousse=0.08, w=12.0, note='il le tient à bout de bras')
        yield from C.tient(X, E, dur=12, tremble=0.5)
        yield from C.frappe(E, X, 'direct_rapide_b', pw=3, glisse=9999.0, recup=2, vite=1.3,
                            reaction=dict(kind='flotte', dx=14.0, dy=2.0, dur=5, tenue=60))
        t2 = tombe(14.0, dur=8)
        yield 5
        C._libere(X); X.look(E); X.pose('colere_poings'); X.flash(3, 0.8)
        C.effet('onde', X.x, X.y + 18.0, 0.8, 'green', 0.0); C.son('onde', 0.7, at=X); R.coup(0.0, 0.3, 0.5)
        C.plan('PM', E, X, cadre='corps', w=13.0, coupe=False, note='la colère de Tango')
        yield 4
        yield from D.join(t2)
        yield from presse(154.6, 't_revers', coups=('t_pied', 't_direct', 't_paume'))
        # dernier coup : vers l'école ; Erzo plante ses gants dans l'angle du corps central (brique)
        yield from a_temps(154.6, X, E, 't_revers', pw=4, reaction='aucune', recup=2)
        MX, MY, MD = -183.0, 222.0, 553.0
        C.plan('PM', E, cadre='corps', w=14.0, libre=True, note='vers le mur de l\'école')
        E.face = 1
        yield from C.vol(E, MX - 18.0, MY, d=MD, dur=12, arc=10.0, rot=0.0, pose=None)
        E.air = True; E.play('s_accroche_au_mur', fps=16, loop='once')
        yield from C.glisse(E, dx=18.0, dur=3)
        D.mark('mur')
        C.prof = MD

        def griffe(y, f=0.8):
            C.effet('etincelles', MX + 9.0, y + 22.0, f, 'white', 180.0); C.effet('debris', MX + 9.0, y + 20.0, 0.5 * f)

        def plane(x, y, d=None, dur=10, arc=0.0, courbe='io', pose='levitation_bras_ecartes', trainee=0, face=None):
            """Tango se déplace en l'air (il ne reste jamais planté sur place)"""
            C._libere(X); X.air = True; X.rot = 0.0; X.jit = 0.0
            X.face = face if face else (1 if x > X.x else -1)
            X.pose(pose)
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

        def assaut(m, dy, dur=10, pose='t_vol', touche=('t_direct', 2), haut=6.0):
            """Tango fond sur le mur : son coup percute la brique à l'instant m ; Erzo vient de bouger"""
            yield from jq(m, dur)
            C.plan('PM', E, X, cadre='corps', w=14.0, coupe=False, note='assaut sur le mur')
            C._libere(X); X.air = True; X.face = 1; X.pose(pose); X.trail_n = 5; X.trail_alpha = 0.5; X.trail_step = 1
            C.son('dash', 0.7, at=X)
            ye = E.y
            t = D.go(bouge_mur(dy, dur=5))
            yield from C.glisse(X, dx=(MX - 12.0) - X.x, dy=(ye + haut) - X.y, dd=MD - X.d, dur=dur, courbe='in')
            X.trail_n = 0; X.pose(*touche)
            C.choc_decor(MX + 8.0, ye + 24.0, d=MD + 3.0, force=0.9, mur=True)
            C.son('coup4', 0.9, at=X, coup=4)
            C.plan('PR', (MX - 4.0, ye + 22.0, MD), cadre='corps', roll=4.0, dur=5, note='la brique éclate')
            X.jit = 0.6
            yield from D.join(t)
            yield 4
            X.jit = 0.0
            return ye

        griffe(MY); C.son('craque', 0.8, at=MX); R.coup(1.0, 0.0, 0.5)
        C.plan('GP', (MX + 4.0, MY + 16.0, MD), cadre='corps', roll=3.0, pousse=0.06, note='ses gants plantés dans la brique')
        t = D.go(plane(MX - 112.0, MY + 34.0, MD, dur=max(12, reste(156.4) - 11), arc=14.0, face=1))
        yield 8
        C.plan('PM', X, E, cadre='corps', w=13.0, note='Tango, devant le mur')
        yield from D.join(t)
        # 1er assaut (156,4 s) : le poing ; Erzo grimpe, la brique éclate
        yield from assaut(156.4, 26.0)
        # il se dégage et le mitraille : Erzo se déplace le long du mur, les boules éclatent derrière lui
        C.plan('PD', E, X, cadre='corps', w=14.0, coupe=False, note='la salve')
        yield from plane(MX - 122.0, E.y + 22.0, MD, dur=7, arc=8.0, pose='t_nargue', face=1)
        X.pose('repousse', 1)
        ts = [D.go(C.glisse(X, dy=-56.0, dur=14, courbe='lin'))]
        for i, dy in enumerate((-26.0, -26.0, -24.0)):
            ts.append(D.go(boule(MX + 2.0, E.y + 20.0, fin=lambda x, y: eclate(x, y, 0.45)), 'fx'))
            yield 4
            ts.append(D.go(bouge_mur(dy, dur=4)))
        yield from D.join(*ts)
        # 2e assaut (158,0 s) : il tombe d'en haut, le pied en avant ; Erzo se laisse glisser
        yield from plane(MX - 70.0, E.y + 78.0, MD, dur=max(4, reste(158.01) - 11), arc=6.0, face=1, trainee=3)
        ye = yield from assaut(158.01, -30.0, dur=9, pose='t_pied', touche=('t_pied', 2), haut=4.0)
        # … son pied reste pris dans la brique : Erzo remonte et le cueille d'un direct (une seule main sur le mur)
        yield from bouge_mur(28.0, dur=5)
        E.face = -1
        yield from C.frappe(E, X, 'grand_direct', pw=4, reaction='aucune', glisse=9999.0, recup=1, vite=1.3)
        X.face = 1
        t = D.go(C.vol(X, MX - 150.0, X.y + 26.0, d=MD, dur=10, arc=6.0, rot=-12.0, pose='hurt'))
        yield from C.glisse(E, dx=MX - E.x, dy=4.0, dur=4)
        E.face = 1; E.pose('s_accroche_au_mur', 2); griffe(E.y, 0.5)
        yield from D.join(t)
        # Tango se reprend, furieux : deux boules… qu'Erzo brise du poing
        C._libere(X); X.rot = 0.0; X.face = 1; X.pose('colere_poings'); X.flash(3, 0.8)
        C.effet('onde', X.x, X.y + 18.0, 0.7, 'green', 0.0, d=MD); C.son('onde', 0.6, at=X)
        yield 3
        X.pose('repousse', 1)

        def brise(x, y):
            C.effet('choc', x, y, 0.7, 'fire', 180.0, d=MD); C.effet('explosion', x, y, 0.22, 'green', 0.0, r=7.0, debris=0, d=MD)
            C.son('explosion1', 0.7, at=x); C.son('coup3', 0.8, at=x); R.coup(-1.0, 0.0, 0.4)
        C.plan('PR', E, cadre='corps', dx=-0.10, w=13.0, coupe=False, note='il brise les boules du poing')
        for i in range(2):
            E.face = -1
            tb = D.go(boule(E.x - 20.0, E.y + 20.0, fin=brise, vit=19.0), 'fx')
            yield max(1, int((E.x - 20.0 - X.x) / 19.0) - 3)
            E.play('direct_rapide_b', fps=24, loop='once')
            yield from D.join(tb)
            yield 2
        D.flash(2, alpha=0.5)
        E.face = 1; E.pose('s_accroche_au_mur', 2)
        # 3e assaut (159,8 s) : il surgit AU-DESSUS, à travers l'éclat : le marteau ; Erzo encaisse et laboure la brique
        yield from jq(159.8, pre(X, 't_marteau') + 4)
        C.plan('PM', E, cadre='corps', w=13.0, coupe=False, note='au-dessus de lui')
        yield from C.teleport(X, x=E.x - 6.0, y=E.y + 30.0, vide=1)
        X.d = MD; X.face = 1
        yield from a_temps(159.8, X, E, 't_marteau', pw=4, reaction='aucune', recup=1)
        E.face = 1; E.pose('s_accroche_au_mur', 2); E.flash(3, 0.8)
        for i in range(8):                                               # il tient : ses gants ouvrent deux sillons dans le mur
            griffe(E.y, 0.7)
            E.y -= 6.5 * (1.0 - i / 9.0)
            yield 1
        C.son('craque', 0.8, at=MX); decor2.degat(D, MX + 30.0, 'fissure', 60.0, y=E.y + 40.0)
        # Tango reprend tout son champ ; Erzo remonte, main après main
        C.plan('PM', X, cadre='corps', w=12.0, libre=True, note='il prend du champ')
        t = D.go(plane(-400.0, E.y + 70.0, 440.0, dur=max(8, reste(161.24) - 3), arc=14.0, face=-1, trainee=3))
        yield max(4, reste(161.24) - 14)
        C.plan('PR', E, cadre='corps', dx=-0.10, w=12.0, note='Erzo remonte')
        yield from bouge_mur(30.0, dur=8)
        yield from D.join(t)
        # 161,2 s : il prend tout son élan (aura, cri) ; la cour tremble
        yield from jq(161.24)
        C.plan('PM', X, cadre='corps', pousse=0.10, hc=X.y - 14.0, w=12.0, note='il prend tout son élan')
        C._libere(X); X.face = 1; X.play('power_up_complet', fps=14, loop='once')
        aura_x = C.aura(X, 'green', dur=max(30, reste(164.09) + 30), niveau=1.3)
        C.effet('onde', X.x, X.y + 18.0, 1.0, 'green', 0.0, d=X.d); C.son('charge', 0.8, at=X); C.son('aura', 0.7, at=X)
        R.coup(0.0, 0.3, 0.5)
        yield 36
        X.play('cri_de_puissance', fps=8, loop='loop')
        C.plan('PR', X, cadre='corps', roll=-5.0, pousse=0.12, hc=X.y - 24.0, w=12.0, note='le cri')
        k = 0
        while reste(164.09) > 13 + 11:                                   # le cri : une onde toutes les 9 images, la cour tremble
            if k % 9 == 0:
                C.effet('onde', X.x, X.y + 18.0, 1.3, 'green', 0.0, d=X.d); C.effet('eclair', X.x, X.y + 18.0, 0.9, 'green', 0.0, d=X.d)
                C.son('onde', 0.8, at=X); R.coup(0.0, 0.5, 0.7)
                if k == 0: D.flash(3, alpha=0.5)
            k += 1
            yield 1
        C.plan('PR', E, cadre='corps', dx=-0.12, pousse=0.10, roll=3.0, note='Erzo, accroché, le voit venir')
        griffe(E.y, 0.5); C.son('craque', 0.5, at=MX)
        yield from bouge_mur(6.0, dur=5)                                 # il raffermit sa prise
        E.jit = 0.4
        yield from jq(164.09, 13)
        E.jit = 0.0
        # … et fonce : Erzo se laisse glisser, le poing de Tango reste planté dans la brique
        C.plan('PM', X, cadre='corps', w=15.0, libre=True, note='la charge')
        C._libere(X); X.air = True; X.face = 1; X.pose('t_vol'); X.trail_n = 6; X.trail_alpha = 0.5; X.trail_step = 1
        C.son('dash', 0.9, at=X); C.effet('vent', 0, 0, 0.8, 'white', 0.0, dur=13)
        ye = E.y

        def glisse_bas():
            yield 7
            yield from bouge_mur(-33.0, dur=6)
        t = D.go(glisse_bas())
        yield from C.glisse(X, dx=(MX - 10.0) - X.x, dy=(ye + 8.0) - X.y, dd=MD - X.d, dur=13, courbe='in')
        X.trail_n = 0; X.pose('t_direct', 2)
        C.stop(aura_x, 4)
        C.choc_decor(MX + 8.0, ye + 26.0, d=MD + 3.0, force=1.0, mur=True)
        decor2.degat(D, MX + 30.0, 'fissure', 70.0, y=ye + 26.0)
        C.son('coup4', 1.0, at=X, coup=4)
        D.mark('plante')
        yield from D.join(t)
        X.jit = 0.7
        C.plan('GP', (MX + 2.0, ye + 26.0, MD), cadre='corps', roll=-4.0, dur=8, note='son poing reste planté dans la brique')
        yield 8
        C.plan('PR', E, X, cadre='corps', roll=3.0, note='appui sur le mur')
        # 31 : Erzo s'appuie sur le mur et le renvoie vers le haut : Tango traverse l'horloge
        yield from a_temps(165.0, E, X, 'uppercut_enflamme', pw=5, reaction='aucune', recup=3, plan=None)
        X.jit = 0.0
        D.mark('appui')
        C.plan('PM', X, cadre='corps', w=15.0, libre=True, note='vers l\'horloge')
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
        C.plan('PD', Point(blocs[0]), cadre='corps', roll=-3.0, w=14.0, garde=False, note='la corniche lâche')
        yield 8
        C.plan('PM', (CHX, 34.0, CHD), cadre='corps', hc=8.0, pousse=0.05, note='Chann, dessous')
        Ch.pose('peur_mains_visage')
        yield 8
        yield from D.join(t_saut)
        # Erzo les voit (en plein bond, il tourne la tête) …
        E.face = 1; E.rot = 0.0; E.pose('saute_pour_attraper', 1)
        C.plan('PR', E, cadre='corps', dx=-0.08, pousse=0.10, roll=3.0, dur=8, note='Erzo les voit')
        yield from C.glisse(E, dy=5.0, dur=8, courbe='out3')
        # … et change la direction de son attaque : il traverse la cour (en profondeur) et pulvérise les débris
        C.plan('PM', E, cadre='corps', w=15.0, libre=True, note='il change de direction')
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
        # 37 : Tango profite de l'ouverture : il surgit, lui attrape le bras, le frappe au ventre…
        C._libere(X); X.air = False; X.y = C.sol; X.d = E.d; X.rot = 0.0
        X.warp(E.x - 38.0, C.sol); X.face = 1
        C.effet('teleport', X.x, X.y + 17.0, 0.8, 'green', 0.0); C.son('tp_in', 0.7, at=X)
        X.trail_n = 4; X.trail_alpha = 0.5; X.trail_step = 1
        E.face = 1; E.pose('garde_profil_b')
        X.pose('t_saisit')
        C.plan('PR', E, X, cadre='corps', roll=-4.0, note='il lui attrape le bras')
        yield 3
        X.trail_n = 0
        yield from C.glisse(X, dx=(E.x - 21.0) - X.x, dur=4)
        E.jit = 0.5; C.son('garde', 0.7, at=E)
        E.look(X)
        if reste(184.25) - pre(X, 't_direct') > 12:                      # il tente de se dégager de l'autre main : arrêté net
            yield 3
            E.jit = 0.0
            yield from C.frappe(E, X, 'direct_rapide_b', pw=2, res='block', recup=1, pousse=0.0, glisse=9999.0, plan=None)
            C._libere(X); X.look(E); X.pose('t_saisit'); E.pose('garde_profil_b'); E.jit = 0.5
        yield from jq(184.25, pre(X, 't_direct'))
        yield from C.frappe(X, E, 't_direct', pw=4, reaction='aucune', recup=1, glisse=9999.0, plan=None)
        E.jit = 0.0; E.pose('douleur_encaisse')
        D.mark('ventre')
        yield 3
        # … le soulève d'un coup de pied, surgit au-dessus de lui, arme à deux mains…
        f_marteau = T(COUPE) - 4                                         # le marteau touche 4 images avant : le béton, PILE à la coupure
        C.plan('PM', E, cadre='corps', w=14.0, libre=True, note='soulevé')
        yield from C.frappe(X, E, 't_pied', pw=3, reaction='aucune', recup=0, glisse=9999.0, vite=1.3)
        E.face = -1
        t = D.go(C.vol(E, E.x + 8.0, 62.0, dur=9, arc=0.0, rot=8.0, pose='hurt', courbe='out3'))
        yield 4
        yield from C.teleport(X, x=E.x + 8.0 - 4.0, y=62.0 + 30.0, vide=2)
        X.d = E.d; X.face = 1; X.air = True; X.pose('t_leve')
        yield from D.join(t)
        aura_f = C.aura(X, 'green', dur=max(6, f_marteau - D.f + 6), niveau=1.2)
        C.son('charge', 0.7, at=X)
        C.plan('PR', X, E, cadre='corps', hc=30.0, roll=5.0, pousse=0.14, w=12.0, note='il arme à deux mains')
        tf = D.go(C.glisse(E, dy=4.0, dur=max(2, f_marteau - D.f - pre(X, 't_marteau')), courbe='out3'))     # suspendu, un instant
        yield from C.jusqua(f_marteau - pre(X, 't_marteau'))
        t_m = D.go(C.frappe(X, E, 't_marteau', pw=5, reaction='aucune', recup=8, glisse=9999.0, plan=None))
        yield from C.jusqua(f_marteau)
        C.stop(aura_f, 3)
        # … et l'écrase contre le béton : la musique s'arrête NET sur le cratère
        C.plan('PM', E, cadre='sol', w=16.0, libre=True, note='il l\'écrase')
        C._libere(E); E.face = -1
        yield from C.vol(E, E.x + 4.0, C.sol, dur=max(1, T(COUPE) - D.f), arc=0.0, rot=0.0, pose='hurt', courbe='in')
        D.mark('coupe')
        # 38 : silence. On n'entend plus que la respiration d'Erzo.
        C._libere(E); E.air = False; E.y = C.sol; E.rot = 0.0; E.pose('ecrase_au_sol')
        poussiere(E.x - 10, 1.0, sens=-1); poussiere(E.x + 10, 1.0, sens=1)
        C.effet('debris', E.x, 3.0, 1.0); C.son('sol', 1.0, at=E); C.son('debris', 0.7, at=E)
        decor2.degat(D, E.x, 'cratere', 54.0, profondeur=E.d); decor2.choc(D, E.x, 0.0, 1.0, profondeur=E.d)
        R.coup(0.0, -1.0, 1.0); D.flash(2, alpha=0.5)
        yield 3
        C.plan('PD', E, cadre='sol', hc=170.0, pousse=0.03, w=3.0, note='Erzo, écrasé contre le béton')

        def descend():                                                   # Tango redescend se poser À CÔTÉ de lui (jamais dessus)
            yield from D.join(t_m)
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
    print('  [s29] échanges : %d ; par type : %s' % (sum(st['uses'].values()), ' '.join('%s×%d(%d)' % (k, v, st['dur'].get(k, 0))
                                                                                         for k, v in sorted(st['uses'].items()))))
    return D


if __name__ == '__main__':
    film3.run(build, 's29', workers=4)
