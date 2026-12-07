"""s28 — « Les fondateurs unis » (#0–53) : combat 12a au sol (5 fondateurs contre Chronox cristal), dispositif anti-raid sur le
toit, cinq TRANSFORMATIONS (Super Ashura, Hyper Erzo, Burning Luna, Super Ink, Super Hanane), combat 12b AÉRIEN, Chronox rattrape.
Musique de l'utilisateur : chronox_transformation.mp3 (130–146 s = transformations, 146–219 s = combat aérien, 219+ = retombée).

  python3 -I scenes2/s28_fondateurs_unis.py [build | png [images…]]   -> out/film2/s28.mp4
Outils réutilisés par s30 : Combat5 (phase aérienne sans sol), Equipe (héros en soutien à l'arrière-plan), kits des formes.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2, sprites
from engine.director import ease
from engine.gfx import W, H

FPS = 30
MUS = 'assets/music/film2/chronox_transformation.mp3'
M0 = 91.0                      # seconde de la musique à l'image 0 (réglé pour que les transformations tombent à 130,6 s)
SOL_CIEL = -9000.0             # « sol » du combat aérien : très loin sous les combattants (personne ne l'atteint)


def _skin_burning():
    """Burning Luna : nuancier relevé sur la planche (transformation_burning : image 1 violette -> image 3 rouge)"""
    sh = sprites.sheet('luna'); an = sh.anim('transformation_burning')
    a = sh.frame(an['frames'][1], an['faces'], False).rgba; b = sh.frame(an['frames'][3], an['faces'], False).rgba
    m = {}
    if a.shape == b.shape:
        for pa, pb in zip(a.reshape(-1, 4).tolist(), b.reshape(-1, 4).tolist()):
            if pa[3] and pb[3] and pa[:3] != pb[:3]: m.setdefault(tuple(pa[:3]), tuple(pb[:3]))
    return m


sprites.SKINS['burning'] = _skin_burning()


# ================================================================================================ moteur : phase aérienne
class Combat5(combat2.Combat):
    """combat2 + phase AÉRIENNE (C.aerien = True, C.sol très bas) : personne ne retombe ; un perso projeté file loin, ralentit et
    se rétablit en vol."""
    aerien = False

    def _plane(self, V):
        V.rot = 0.0; self._pose(V, 'guard')

    def _r_chute(self, V, d=0, g=0.75, a_terre=True):
        if not self.aerien:
            yield from combat2.Combat._r_chute(self, V, d, g, a_terre); return
        self._plane(V)
        yield 1

    def _r_envol(self, V, d, vx=17.0, vy=4.5, g=0.42, frott=0.99, fin='sol', mur=None, releve=True):
        if not self.aerien:
            yield from combat2.Combat._r_envol(self, V, d, vx, vy, g, frott, fin, mur, releve); return
        vx = d * abs(vx); vy = float(vy)
        self._joue(V, 'air', air=True, dur=14); V.rot = 0.0
        self._trainee(V, 18, 4, 0.4)
        self.effet('vent', 0, 0, 0.8, 'white', 0 if d > 0 else 180, dur=14)
        while abs(vx) > 2.0:
            V.x += vx; V.y += vy; vx *= 0.9; vy *= 0.9
            yield 1
        self._plane(V)

    def _r_bas(self, V, d, vitesse=21.0, angle=58.0, rebond=True, releve=True):
        if not self.aerien:
            yield from combat2.Combat._r_bas(self, V, d, vitesse, angle, rebond, releve); return
        a = math.radians(angle)
        vx, vy = d * vitesse * math.cos(a), -vitesse * math.sin(a)
        self._joue(V, 'air', air=True, dur=10); self._trainee(V, 14, 4, 0.4)
        k = 0.88 if releve else 0.94                    # releve=False : il tombe longtemps (jusqu'à ce qu'on le rattrape)
        while math.hypot(vx, vy) > 2.0:
            V.x += vx; V.y += vy; vx *= k; vy *= k
            yield 1
        self._plane(V)


class Equipe:
    """les héros qui ne mènent pas l'action restent EN SOUTIEN à l'arrière-plan (profondeur, vol stationnaire autour de X) ;
    eq.mene(h…) fait entrer ces héros dans le plan de l'action (d = 0) et renvoie les autres en soutien."""
    PLACES = [(-190, 64, 150), (200, 80, 200), (-255, -36, 120), (262, -24, 240), (24, 132, 270)]

    def __init__(self, D, C, X, heros):
        self.D, self.C, self.X = D, C, X
        self.h = list(heros); self.actifs = set(); self.hors = set(); self.on = False
        self.cx, self.cy = X.x, X.y
        D.go(self._run())

    def plane(self, h):
        h.rot = 0.0; h.trail_n = 0
        self.C._joue(h, 'idle', loop='loop')

    def mene(self, *hs, net=()):
        for h in self.h:
            if h in hs:
                self.actifs.add(h)
                if h in net: h.d = 0.0
            elif h in self.actifs:
                self.actifs.discard(h); self.C._libere(h); self.plane(h)

    def _run(self):
        t = 0
        while True:
            t += 1
            X = self.X
            self.cx += (X.x - self.cx) * 0.07; self.cy += (X.y - self.cy) * 0.07
            for k, h in enumerate(self.h):
                if h in self.hors: continue
                if h in self.actifs:
                    if h.d: h.d = 0.0 if abs(h.d) < 3 else h.d * 0.5
                    continue
                if not self.on: continue
                dx, dy, dd = self.PLACES[k % len(self.PLACES)]
                tx = self.cx + dx; ty = self.cy + dy + 4.0 * math.sin(t * 0.07 + k * 1.7)
                h.x += (tx - h.x) * 0.10; h.y += (ty - h.y) * 0.10; h.d += (dd - h.d) * 0.14
                h.face = 1 if X.x >= h.x else -1
            yield 1


# ================================================================================================ kits (C.regle)
COUPS_X = ['coup_de_poing', 'griffe', 'coup_de_pied', 'griffe_ronde', 'coup_de_poing_2', 'coup_de_pied_haut', 'griffe_lourde',
           'coup_de_pied_tournant', 'poussee_energie']


def kit_chronox(C, X, ciel=False):
    neutre = ('flotte', 0) if ciel else ('bouclier_ombre', 1)
    return C.regle(X, coups_sol=COUPS_X, coups_air=COUPS_X, lanceur='uppercut_griffe', smash='tranche_verticale', garde=neutre,
                   touche=('touche', 1), projete='projete', a_terre='a_terre', se_releve=False, course='dash', saut='saute',
                   chute='tombe', atterrit='atterrit', derape=('flotte', 0) if ciel else ('idle_combat', 0), charge=('charge', 1),
                   rayon=('tir_rayon_noir', 3), essouffle=('epuise', 0), vol='dash_vol', vole=True, scheme='purple',
                   repos='flotte' if ciel else 'idle_combat', vitesse=22.0)


def kit_normal(C, AS, ER, LU, IK, HN):
    """formes normales (combat 12a, au sol)"""
    C.regle(AS, coups_sol=['coup_tranchant', 'coup_de_pied_haut', 'coup_de_pied_retourne'], garde=('garde', 1), touche=('touche', 0),
            projete=('projete_en_arriere', 1), a_terre=('rebond_au_sol', 5), se_releve=False, course='court', saut='saute',
            chute='tombe', atterrit='atterrit', derape=('freine', 2), charge='charge_poings_serres', essouffle='blesse_debout')
    C.regle(ER, coups_sol=['direct_gauche', 'grand_direct', 'direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant'],
            lanceur='uppercut_enflamme', garde='neutre_garde_profil', touche=('touche', 0), projete=('touche', 1),
            a_terre=('tombe_assis_sonne', 4), se_releve=False, course='sprint', saut='bond_poing_leve', chute='chute',
            atterrit='atterrit', derape=('derape', 1), charge='arme_le_poing', essouffle='assis_epuise')
    C.regle(LU, coups_sol=['coup_de_pied_croissant_enflamme', 'balayage_et_pied_tournoyant_enflamme', 'coup_de_pied_croissant'],
            garde='en_garde', touche='touche', projete=('projetee_en_arriere', 0), a_terre=('a_plat_ventre', 1), se_releve=False,
            course='sprint', saut='saute_ressort', chute=('chute_bras_ecartes', 0), derape=('derape', 1),
            charge=('flammes_dans_les_mains_3_4', 4), rayon=('lance_boule_de_feu', 5), essouffle='accroupie_de_face_reception',
            scheme='fire')
    C.regle(IK, coups_sol=['poussee_psychique'], coups_air=['poussee_psychique'], garde='garde_poings_leves',
            touche=('projete_en_arriere', 0), projete=('projete_en_arriere', 1), a_terre='genou_a_terre', se_releve=False,
            course='court', saut='saute', chute='tombe', derape='pret_au_combat', charge=('psychokinese_aura', 1),
            essouffle='genou_a_terre', vol='vol_horizontal', vole=True, scheme='cyan')
    C.regle(HN, coups_sol=['attaque_en_boule'], coups_air=['attaque_en_boule'], garde='genoux_flechis', touche=('touche', 0),
            projete=('touche', 1), a_terre='ko_au_sol', se_releve=False, course='court', saut='saut_ressort', boule='boule',
            derape='genoux_flechis', charge='recroquevillee', essouffle='accroupie', scheme='green', vitesse=30.0)


def kit_ultime(C, h, qui):
    """formes ultimes : elles VOLENT (voulu par le script, Hyper Erzo compris). qui = 'AS' | 'ER' | 'LU' | 'IK' | 'HN'"""
    if qui == 'AS':
        cp = ['coup_de_poing', 'combo_poings', 'coup_de_pied', 'griffe', 'combo_poings_2', 'coup_de_pied_haut', 'tranche_chaos']
        C.regle(h, coups_sol=cp, coups_air=cp, garde=('garde', 3), touche=('touche', 1), projete='projete', a_terre=('a_terre', 2),
                se_releve='se_releve_genou', course='court', saut=('idle_vol', 0), chute=('idle_vol', 0), derape=('idle_vol', 0),
                charge=('charge_bras_leve', 4), rayon=('lance_du_chaos', 3), essouffle=('se_releve_genou', 0), vol='dash',
                vole=True, scheme='gold', repos='idle_vol', vitesse=24.0)
    elif qui == 'ER':
        cp = ['direct_gauche', 'grand_direct', 'direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant']
        C.regle(h, coups_sol=cp, coups_air=cp, lanceur='uppercut_enflamme', garde='neutre_garde_profil', touche=('touche', 0),
                projete=('touche', 1), a_terre=('tombe_assis_sonne', 4), se_releve=False, course='sprint', saut=('chute', 0),
                chute=('chute', 0), derape=('chute', 0), charge='arme_le_poing', essouffle='assis_epuise', vol='planer', vole=True,
                scheme='pink', repos=('chute', 0), vitesse=22.0)
    elif qui == 'LU':
        fr = h.sh.anim('dash_enflamme')['frames']
        h.sh.add_anim('comete', list(fr[:3]), fps=18, loop='once', ancre='centre')            # sans les images sombres de la fin
        fr = h.sh.anim('explosion_de_rage')['frames']
        h.sh.add_anim('explosion_feu', list(fr[:5]), fps=11, loop='once', ancre='pieds')
        cp = ['coup_de_pied_croissant_enflamme', 'balayage_et_pied_tournoyant_enflamme', 'coup_de_pied_croissant']
        C.regle(h, coups_sol=cp, coups_air=cp, saut=('chute_bras_ecartes', 0), derape=('chute_bras_ecartes', 0), vol='comete',
                vole=True, scheme='fire', repos=('chute_bras_ecartes', 0), vitesse=22.0)
    elif qui == 'IK':
        C.regle(h, coups_sol=['poussee_psychique'], coups_air=['poussee_psychique'], garde='garde_poings_leves',
                touche=('projete_en_arriere', 0), projete=('projete_en_arriere', 1), a_terre='genou_a_terre', se_releve=False,
                course='court', saut='saute', chute='tombe', derape='levitation_calme', charge=('psychokinese_aura', 1),
                essouffle='genou_a_terre', vol='vol_horizontal', vole=True, scheme='cyan', repos='levitation', vitesse=22.0)
    elif qui == 'HN':
        C.regle(h, coups_sol=['attaque_en_boule'], coups_air=['attaque_en_boule'], garde='genoux_flechis', touche=('touche', 0),
                projete=('touche', 1), a_terre='ko_au_sol', se_releve=False, course='court', saut='saut_ressort', boule='boule',
                derape=('saut_ressort', 0), charge='recroquevillee', essouffle='accroupie', vol='boule', vole=True, scheme='green',
                repos=('saut_ressort', 0), vitesse=32.0)
    return h


AURA = {'AS': 'gold', 'ER': 'pink', 'LU': 'fire', 'IK': 'white', 'HN': 'green'}


def coupe_fx(D):
    """coupe faite à la main (changement de lieu) : les effets posés dans le monde s'arrêtent (sauf ceux marqués keep)"""
    for e in D.fxs:
        if e.get('keep'): continue
        if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
    for a in D.actors: a.trail_n = 0


class Outils:
    """petites briques communes à s28 et s30 (auras qui survivent aux coupes, vol, prise télékinétique, éclairs d'Hanane…)"""

    def __init__(self, D, S, C, X, qui):
        self.D, self.S, self.C, self.X = D, S, C, X
        self.qui = qui                                  # {acteur: 'AS' | 'ER' | …} des héros TRANSFORMÉS
        self.cles = []                                  # automatisation de la musique [(image, dB)]

    def niveau(self, db, rampe=10):
        if self.cles: self.cles.append((max(self.cles[-1][0] + 1, self.D.f - rampe), self.cles[-1][1]))
        self.cles.append((max(self.D.f, self.cles[-1][0] + 1 if self.cles else 0), db))

    def auras(self, niveau=1.3):
        D, C, X = self.D, self.C, self.X
        for a, q in self.qui.items():
            C.stop(a.c2.get('aura'), 0)
            if not a.visible: a.c2['aura'] = None; continue
            a.c2['aura'] = C.aura(a, AURA[q], 100000, niveau)
            for e in a.c2['aura']: e['keep'] = True
        C.stop(X.c2.get('aura'), 0); X.c2['aura'] = None
        if X.visible:
            h = X.sh.stand_h * 1.75
            X.c2['aura'] = [D.fx('r_aura', 100000, 'under', attach=X, h=h, l=h * 0.4, couleur='chaos', sombre=True, intensite=0.9)]
            X.c2['aura'][0]['keep'] = True

    def cache(self, acteurs, on=True):
        for a in acteurs: a.visible = not on
        self.auras()

    def vole_vers(self, h, x, y, dur=10):
        C = self.C
        C._joue(h, 'fly', fps=20, air=True)
        if abs(x - h.x) > 2: h.face = 1 if x > h.x else -1
        x0, y0 = h.x, h.y
        h.trail_n = 4; h.trail_alpha = 0.4; h.trail_step = 1
        C.son('whoosh2', 0.4, at=h)
        for i in range(1, int(dur) + 1):
            u = ease(i / dur, 'io'); h.x = x0 + (x - x0) * u; h.y = y0 + (y - y0) * u
            yield 1
        h.trail_n = 0; h.look(self.X); C._pose(h, 'guard')

    def tient(self, dur, pose=('touche_lourd', 1)):
        """prise TÉLÉKINÉTIQUE d'Ink sur Chronox : liseré cyan, arcs, il tremble sur place pendant dur images"""
        D, C, X = self.D, self.C, self.X
        C._libere(X); X.rot = 0.0; X.pose(*pose)
        rim0 = X.rim
        self.S.rim(X, color='#5ff4ff', amt=1.0, light=None, halo=0.8)
        D.fx('r_eclair', int(dur), 'over', attach=X, off=(0, 18), r=26, n=4, couleur='cyan')
        C.son('puissance/teleportation/magie_resonance_01', 0.6, at=X, dur=dur / FPS + 0.2, fo=0.2)

        def g():
            for _ in range(int(dur)):
                X.jit = 1.0
                yield 1
            X.rim = rim0
        return D.go(g())

    def au_contact(self, A, fn):
        """appelle fn() à l'image de CONTACT du prochain coup de A (les briques posent une marque « contact_<planche>_… »)"""
        D = self.D; f0 = D.f; cle = 'contact_' + A.char

        def g():
            for _ in range(240):
                if any(k.startswith(cle) and v >= f0 for k, v in D.marks.items()):
                    fn(); return
                yield 1
        D.go(g())

    def eclats(self, n=14, force=6.0):
        """le cristal de Chronox se fissure : éclats + craquement"""
        D, C, X = self.D, self.C, self.X
        D.fx('r_cristal', 36, 'over', mode='eclats', x=X.x, y=X.y + X.mid, n=n, force=force, dir=90, ouverture=360, taille=2.4, sol=C.sol)
        C.son('puissance/verre/glace_craque_01', 0.8, at=X)

    def eclairs_hanane(self, HN, n=2, pw=2):
        """Hanane traverse Chronox en boule à toute vitesse, n fois (un côté puis l'autre), éclair vert à chaque passage"""
        D, C, X = self.D, self.C, self.X
        for i in range(int(n)):
            d = 1 if X.x >= HN.x else -1
            yield from C.frappe(HN, X, 'attaque_en_boule', pw=pw, vite=1.4, recup=1, glisse=60.0,
                                reaction=dict(kind='flotte', dx=5, dy=0, tenue=3))
            D.fx('r_eclair', 8, 'over', x=HN.x, y=HN.y + 18, x2=X.x, y2=X.y + X.mid, couleur='vert'); C.son('eclair', 0.6, at=HN)
            HN.play('boule', fps=30, loop='loop'); HN.trail_n = 5; HN.trail_alpha = 0.5; HN.trail_step = 1
            x0, y0 = HN.x, HN.y
            for k in range(1, 6):
                HN.x = x0 + d * 150 * k / 5; HN.y = y0 + (16 if i % 2 else -12) * k / 5
                yield 1
            HN.trail_n = 0

    def foudre_hanane(self, HN, dur=22):
        """décharge d'électricité verte du doigt d'Hanane jusqu'à Chronox"""
        D, C, X = self.D, self.C, self.X
        C._libere(HN); HN.look(X); HN.pose('eclair_du_doigt', 1)
        C.son('puissance/electricite/decharge_tesla_01', 0.9, at=HN)
        ox, oy = C._bouche(HN)
        e = D.fx('r_eclair', int(dur), 'over', x=ox, y=oy, x2=X.x, y2=X.y + X.mid, couleur='vert', branches=3, epaisseur=0.7)
        C._libere(X); C._pose_touche(X, HN)
        for i in range(int(dur)):
            X.jit = 1.4; D.fx_set(e, x2=X.x, y2=X.y + X.mid)
            if i % 5 == 0:
                X.flash(1, 0.6); C.effet('etincelles', X.x, X.y + X.mid, 0.5, 'green', 90.0, spread=360)
            yield 1
        C._plane(X)


def pose_ciel(D, dore=0.0):
    decor2.pose(D, 'ciel', lumiere='crepuscule')
    D.bg = dict(D.bg)
    D.bg['mix'] = (decor2.variante('ciel', 'dore'), float(dore)) if dore else (decor2.variante('ciel', 'nuit'), 0.28)


# ================================================================================================ la scène
def build(duree=185.0):
    D, S = kit.scene(duree, vue='r2:cour:ruine', lumiere='crepuscule')
    decor2.degat(D, 40, 'cratere', 150)                                   # le grand cratère laissé par s26
    D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('cour', 'orage', 'ruine'), 0.4)   # crépuscule sombre
    F = film2.Film(D, 28)
    X = F.acteur('Chronox', x=60, face=-1, cle='chronox2')
    AS = F.acteur('Ashura', x=-170, face=1); IK = F.acteur('Ink', x=-300, face=1); LU = F.acteur('Luna', x=-390, face=1)
    ER = F.acteur('Erzo', x=250, face=-1); HN = F.acteur('Hanane', x=560, face=-1)
    EV = F.acteur('Evan', x=120, face=1); DK = F.acteur('Darky', x=-960, face=1); SK = F.acteur('Sasaki', x=-900, face=-1)
    HEROS = [ER, AS, LU, IK, HN]; TOUS = HEROS + [X]
    NOM = {AS: 'AS', ER: 'ER', LU: 'LU', IK: 'IK', HN: 'HN'}
    for a in (EV, DK, SK): a.visible = False
    im = lambda m: int(round((m - M0) * FPS))

    def main():
        C = Combat5(D, S, X, AS, ER, LU, IK, HN, bornes=(-2400, 2400))
        kit_chronox(C, X); kit_normal(C, AS, ER, LU, IK, HN)
        O = Outils(D, S, C, X, {})
        eq = Equipe(D, C, X, HEROS)
        O.auras()
        O.niveau(-3.0)
        kit.sfx(D, 'puissance/vent/vent_continu_03', 0.22, dur=38, fi=0.5, fo=1.5)

        def attends(m, nom):
            cible = im(m)
            print(f'  [calage] {nom} : image {D.f}, cible {cible} ({(cible - D.f) / FPS:+.1f} s)')
            while D.f < cible: yield 1

        def gros(a, **kw):
            kit.gros_plan(D, a, **kw); O.auras()

        # ======================================================================== combat 12a (#0–3) : au sol, formes normales
        def hanane_court():
            """Hanane parcourt le champ de bataille à grande vitesse (arrière-plan, traînée verte)"""
            HN.d = 80.0
            for sens in (-1, 1, -1):
                HN.face = sens; HN.play('court', fps=18, loop='loop')
                HN.trail_n = 5; HN.trail_alpha = 0.5; HN.trail_step = 1
                C.son('dash', 0.4, at=HN)
                x1 = X.x + sens * 540; k = 0
                while (x1 - HN.x) * sens > 0:
                    HN.x += sens * 26; k += 1
                    if k % 4 == 0: D.fx('r_eclair', 5, 'under', x=HN.x, y=18, r=15, n=3, couleur='vert', d=80.0)
                    yield 1
                HN.trail_n = 0
                yield 16
            HN.d = 0.0; HN.face = -1; C._pose(HN, 'guard')

        C.sujets(AS, X)
        yield from C.epuise(AS, X, dur=14, pose=False); C.reprise()
        th = D.go(hanane_court())
        yield from C.ruee(AS, X, 'coup_tranchant', pw=2, res='block')                       # Chronox pare sans effort
        yield from C.combo(AS, X, ['coup_de_pied_haut', 'coup_tranchant', 'coup_de_pied_retourne'], pw=1, pw_fin=3, fin='recul',
                           blocs=(0, 1))
        C.sujets(ER, X)                                                                    # Erzo de l'autre côté
        yield from C.ruee(ER, X, 'grand_direct', pw=3)
        yield from C.combo(ER, X, ['direct_gauche', 'direct_rapide_b', 'grand_direct_b'], pw=1, pw_fin=2, fin='recul', blocs=(1, 2))
        yield from C.frappe(X, ER, 'griffe_lourde', pw=4, reaction=dict(kind='envol', vx=22, fin='pieds'))   # un revers : Erzo vole
        yield from D.join(th)
        C.sujets(HN, X)                                                                    # Hanane surgit : parée, balayée
        yield from C.ruee(HN, X, 'attaque_en_boule', pw=2, res='block')
        yield from C.frappe(X, HN, 'coup_de_pied_tournant', pw=3, reaction=dict(kind='envol', vx=15, fin='sol'), recup=2)

        # Chronox tire une vague sombre sur Ink : Luna dresse une barrière de flammes
        C._libere(X); X.look(IK); C.sujets(X, IK, LU, meneur=X)
        d = -1 if IK.x < X.x else 1
        bx = IK.x - d * 80
        LU.look(X); LU.play('balayage_de_feu_circulaire', fps=18, loop='once')
        X.play('vague_sombre', fps=12, loop='once'); C.son('whoosh3', 0.6, at=X)
        yield 5
        C.son('puissance/feu/souffle_flamme_03', 0.9, at=bx)
        for k in (-1, 0, 1):
            D.fx('r_feu', 64, 'over', mode='foyer', x=bx + k * 15, y=0, l=13, h=66 + 12 * (k == 0), fadein=4)
        decor2.lumiere(D, bx, 30, '#ff8a1c', 0.9, 170, 60)
        ox, oy = X.x + d * 26, X.y + 22
        e = D.fx('r_boule', 60, 'over', x=ox, y=oy, r=9, couleur='chaos', sombre=True)
        x = ox
        while (bx - x) * d > 10:
            x += d * 17; D.fx_set(e, x=x, y=oy)
            yield 1
        D.stop_fx(e, 0)
        C.explosion(bx - d * 8, oy, 0.6, 'purple')
        C._pose(LU, 'guard')
        yield 10

        # Ink l'immobilise ; Ashura et Erzo frappent de chaque côté
        C._libere(IK); IK.look(X); IK.pose('psychokinese_aura', 1)
        tt = O.tient(52)
        C.sujets(X, AS, ER, meneur=X)
        yield 10
        t2 = kit.maintenant(D, C.frappe(ER, X, 'grand_direct', pw=3, reaction='aucune'))
        yield from C.frappe(AS, X, 'coup_de_pied_retourne', pw=3, reaction='aucune')
        yield from D.join(t2)
        yield 6
        # … il se libère : VAGUE D'ÉNERGIE NOIRE, tout le groupe est projeté au sol
        tt.alive = False; X.rim = None
        C._libere(X); X.play('eclat', fps=11, loop='once'); C.son('charge', 0.7, at=X, dur=0.5)
        yield 7
        C.ralenti('moyen', at=0)
        x, y = X.x, X.y + X.mid
        D.fx('r_explosion', 34, 'over', x=x, y=y, r=110, force=1.0, couleur='chaos', sol=0.0)
        D.fx('r_onde', 24, 'under', x=x, y=0, r=460, plat=0.26, force=1.0, couleur='violet')
        D.fx('r_ombre', 54, 'over', mode='fumee', x=x, y=4, n=16, taille=14)
        C.son('explosion3', 1.0, at=x); C.son('souffle', 0.9, at=x); C.rig.coup(0.0, 0.4, 1.0)
        decor2.choc(D, x, 0, 1.0, rayon=900); decor2.degat(D, x, 'fissure', 90)
        for h, vx in ((AS, 12), (ER, 14), (LU, 8), (IK, 10), (HN, 13)):
            dh = 1 if h.x >= x else -1
            C._libere(h); C._pose_touche(h); h.y = max(h.y, 0.0)
            S.act(h, C._r_envol(h, dh, vx=vx, vy=4.2, fin='sol', releve=False))
        C.sujets(X, AS, ER, meneur=X)
        C._pose(X, 'idle')
        yield from C.attendre(*HEROS, maxi=90)
        yield 8
        D.mark('fin_12a'); print(f'  [calage] fin 12a : image {D.f}')

        # ---- #4–6 : Chronox
        C.camera(False); O.niveau(-9.0)
        gros(X)
        yield from F.L(4, geste='parle', fps=5)
        kit.plan_large(D, X.x - 90, z=3.5); O.auras()                                       # #5 : il avance lentement
        X.face = -1; X.play('marche', fps=9, loop='loop')
        for _ in range(42):
            X.x -= 0.85
            yield 1
        X.pose('regarde_de_haut')
        gros(X)
        yield from F.L(6, pose='regarde_de_haut')

        # ======================================================================== #7–10 : le toit, le dispositif anti-raid
        O.cache(TOUS, True)
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='toit')
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('cour', 'orage', 'toit'), 0.4)
        EV.visible = True; EV.pose('tend_la_main')
        kit.plan_groupe(D, EV, z=5.4)
        lr, lh = EV.sh.lead_point(EV.gk, EV.faces, EV.air)
        hx, hy = EV.x + EV.face * (lr + 5), EV.y + lh + 2
        noyau = D.fx('r_boule', 400, 'over', x=hx, y=hy, r=[(0, 2.5), (150, 5.0)], couleur='orange', eclairs=2)
        D.fx('r_lueur', 400, 'over', x=hx, y=hy, r=[(0, 20), (150, 46)], couleur='orange', intensite=0.7, sol=False)
        kit.sfx(D, 'puissance/charge/charge_longue_01', 0.6, dur=5.5, fo=0.5)
        yield 16
        yield F.info('DISPOSITIF ANTI-RAID', F.texte(8), style='role', dur=76)             # #8, mot pour mot
        D.fx_set(noyau, couleur='or')
        yield F.info('DISPOSITIF ANTI-RAID', F.texte(9), style='ok', dur=70)               # #9, mot pour mot
        kit.plan_large(D, EV.x + 110, z=3.4)                                               # #10 : cinq rayons quittent le dispositif
        D.fx('r_boule', 40, 'over', x=hx, y=hy, r=6.0, couleur='or', eclairs=3)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_03', 0.8)
        C.son('rayon_arc', 0.7, dur=1.3, fo=0.3)
        for k in range(5):
            D.fx('r_faisceau', 30, 'over', x0=hx, y0=hy, x1=hx + 150 + 110 * k, y1=hy + 330 - 22 * k, largeur=3.2, couleur='or',
                 pousse=7, delay=3 * k, sol=None)
        D.flash(5, alpha=0.5)
        yield 34

        # ---- retour dans la cour : les rayons atteignent les combattants
        EV.visible = False
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('cour', 'orage', 'ruine'), 0.4)
        X.warp(70, 0); X.face = -1; C._pose(X, 'idle')
        for h, hx_ in ((LU, -440), (AS, -310), (IK, -190), (ER, 250), (HN, 360)):
            C._libere(h); h.warp(hx_, 0); h.d = 0.0; h.face = 1 if hx_ < X.x else -1; C._pose(h, 'down')
        O.cache(TOUS, False)

        def rayon_sur(h, delai):
            D.fx('r_faisceau', 34, 'over', x0=h.x - 150, y0=330, x1=h.x, y1=h.y + 10, largeur=4.0, couleur='or', pousse=5, delay=delai,
                 sol=0.0)
            D.fx('r_lueur', 60, 'over', x=h.x, y=h.y + 12, r=44, couleur='or', intensite=0.9, sol=False, delay=delai + 5)

        def se_redresse(h, attente):
            yield attente
            C._pose(h, 'essouffle')
            yield 16
            C._pose(h, 'guard')

        kit.plan_groupe(D, LU, AS, IK, z=4.3); O.auras()
        C.son('rayon_arc', 0.6, dur=1.2, fo=0.3)
        for k, h in enumerate((LU, AS, IK)):
            rayon_sur(h, 3 * k); S.act(h, se_redresse(h, 14 + 3 * k))
        yield 38
        kit.plan_groupe(D, ER, HN, z=5.0); O.auras()
        C.son('rayon_arc', 0.6, dur=1.0, fo=0.3)
        for k, h in enumerate((ER, HN)):
            rayon_sur(h, 3 * k); S.act(h, se_redresse(h, 12 + 3 * k))
        yield 34

        # ---- #11–17 : chacun découvre l'énergie
        gros(AS); AS.pose('regard_baisse')                                                 # #11 : il regarde ses mains
        ea = C.aura(AS, 'gold', 300, 0.45)
        kit.sfx(D, 'puissance/charge/aura_04', 0.5, dur=3.0, fo=0.6)
        yield 26
        yield from F.L(12, pose='regard_baisse')
        C.stop(ea, 4)
        kit.plan_groupe(D, LU, z=5.6); O.auras()                                           # #13 : Luna s'élève, ses flammes changent
        C._libere(LU); LU.pose('chute_bras_ecartes', 0)
        D.fx('r_aura', 26, 'under', attach=LU, h=70, l=26, couleur='feu', intensite=0.9, fadeout=8)
        D.fx('r_aura', 34, 'under', attach=LU, h=74, l=28, couleur='rose', intensite=1.0, delay=20, fadein=8)
        kit.sfx(D, 'puissance/feu/propagation_feu_01', 0.6, dur=1.8, fo=0.4)
        for i in range(1, 49):
            LU.y = 26.0 * ease(i / 48, 'io')
            yield 1
        kit.plan_groupe(D, IK, z=5.6); O.auras()                                           # #14 : Ink, lumière blanche et dorée
        C._libere(IK); IK.pose('psychokinese_aura', 0)
        ei = C.aura(IK, 'white', 200, 0.6) + C.aura(IK, 'gold', 200, 0.3)
        yield 30
        C.stop(ei, 4)
        kit.plan_groupe(D, ER, HN, z=5.0); O.auras()                                       # … électricité d'Hanane, Erzo clignote
        C._libere(HN); HN.pose('genoux_flechis'); HN.look(ER)
        D.fx('r_eclair', 150, 'over', attach=HN, off=(0, 17), r=26, n=5, couleur='vert'); garde = D.fxs[-1]; garde['keep'] = True
        kit.sfx(D, 'puissance/electricite/arc_continu_01', 0.5, dur=2.0, fo=0.5)
        C._libere(ER); ER.pose('tete_baissee_de_face')

        def clignote():
            k = 0
            while True:
                ER.white = 0.75 if (k // 3) % 2 == 0 else 0.0
                k += 1
                yield 1
        tc = D.go(clignote(), 'fx')
        yield 34
        gros(ER)
        yield from F.L(15, pose='parle_bouche_ouverte')
        ER.play('regarde_en_haut', fps=8, loop='once')                                     # #16 : il regarde vers l'école
        yield 16
        yield from F.L(17, pose='regarde_en_haut_fixe')
        tc.alive = False; ER.white = 0.0
        D.stop_fx(garde, 0); garde['keep'] = False
        D.mark('transfo')

        # ======================================================================== #18–24 : les transformations (130,6 s)
        yield from attends(130.6, 'transformations')
        O.niveau(-2.0)
        C.camera(True, coupe=True)

        def monte(h, dy=40.0, dur=26):
            y0 = h.y
            for i in range(1, dur + 1):
                h.y = y0 + dy * ease(i / dur, 'out')
                yield 1

        def ultime(h, cle):
            q = NOM[h]
            if cle: C.devient(h, cle)
            kit_ultime(C, h, q)
            O.qui[h] = q
            if q == 'LU':
                def g():
                    LU.play('transformation_burning', fps=8, loop='once')                  # flash, violet, rose, rouge
                    yield 14
                    LU.skin = 'burning'; eq.plane(LU)
                S.act(LU, g())
            elif q == 'HN':
                def g():
                    HN.play('transformation_puissance', fps=7, loop='once')
                    yield 16
                    eq.plane(HN)
                S.act(HN, g())
            elif q == 'IK':
                def g():
                    IK.play('activation_levitation', fps=12, loop='once')
                    yield 18
                    eq.plane(IK)
                S.act(IK, g())
            else:
                eq.plane(h)

        for h, cle, sc, nom, coul in ((AS, 'superashura', 'gold', 'SUPER ASHURA', '#ffd24a'), (ER, 'hypererzo', 'pink', 'HYPER ERZO', '#ffb0ea'),
                                      (LU, None, 'fire', 'BURNING LUNA', '#ff7a2a'), (IK, 'superink', 'white', 'SUPER INK', '#eaffff'),
                                      (HN, 'superhanane', 'green', 'SUPER HANANE', '#a8ff40')):
            C.sujets(h, meneur=h); C.rig.coupe()
            yield from C.transformation(h, dur=44, scheme=sc, change=lambda h=h, cle=cle: ultime(h, cle), niveau=1.5, ralenti=False)
            for e in h.c2['aura']: e['keep'] = True
            if h is IK: IK.c2['scheme'] = 'cyan'                                           # ses pouvoirs restent cyan
            D.ui('big_text', 40, text=nom, y=H * 0.80, size=124, fill=coul, stroke=9)
            D.go(monte(h))
            yield 34

        # ---- #25–26 : l'onde de lumière ; les cinq s'élèvent devant Chronox
        C.camera(False)
        X.warp(112, 0); X.face = -1; C._libere(X); X.pose('idle_combat')
        for h, (hx_, hy_) in ((ER, (0, 40)), (AS, (-48, 64)), (LU, (-98, 44)), (IK, (-150, 68)), (HN, (-200, 42))):
            C._libere(h); h.warp(hx_, hy_ - 26); h.face = 1; eq.plane(h); D.go(monte(h, 26.0, 30))
        kit.plan_groupe(D, *HEROS, X); O.auras()
        yield from attends(145.75, 'onde de lumière')
        D.flash(9, alpha=0.95)
        D.fx('r_onde', 36, 'under', x=-100, y=50, r=1500, force=1.0, couleur='or')
        decor2.choc(D, -100, 40, 1.0, rayon=2400)
        C.son('explosion3', 0.9, at=-100); C.son('souffle', 0.9); kit.sfx(D, 'puissance/teleportation/magie_resonance_02', 0.8)
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('cour', 'dore', 'ruine'), 0.75)   # lumière dorée des formes
        D.cam.shake(9.0, 14)
        yield 44
        O.niveau(-8.0)
        gros(X); X.pose('surpris')
        yield from F.L(27, pose='surpris')
        X.pose('idle_combat')
        gros(ER)
        yield from F.L(28, pose='neutre_garde_profil')
        ER.play('poings_entrechoques', fps=11, loop='once')                                # #29 : il fait craquer ses poings
        yield 6
        C.son('coup2', 0.8, at=ER); C.effet('etincelles', ER.x + ER.face * 9, ER.y + 20, 0.5, 'white', 90.0, spread=360)
        yield 12
        yield from F.L(30, pose='poings_entrechoques_fixe')

        # ---- #31 : les cinq foncent ; Chronox est envoyé dans le ciel
        O.niveau(-2.5)
        C.camera(True, coupe=True); C.sujets(ER, X, meneur=ER)
        for k, h in enumerate((AS, LU, IK, HN)):
            S.act(h, C._fonce(h, X, None, marge=30.0, ecart=42.0 + 16 * k))
        yield from C.frappe(ER, X, 'uppercut_enflamme', pw=5, ralenti='moyen', recup=3,
                            reaction=dict(kind='haut', hauteur=340, dx=30, montee=13, flotte=40))
        D.fx('r_onde', 22, 'under', x=X.x, y=20, r=380, force=1.0, couleur='or'); C.son('explosion2', 0.9, at=X)
        C.rig.meneur = X
        for h in HEROS:
            S.act(h, monte(h, 150.0, 14)); C._joue(h, 'fly', fps=20, air=True)
        yield 9

        # ======================================================================== combat 12b (#32–43) : dans le ciel
        coupe_fx(D)
        pose_ciel(D)
        C.aerien = True; C.sol = SOL_CIEL; C.bornes = None
        kit_chronox(C, X, ciel=True)
        for a in TOUS: C._libere(a)
        X.warp(0, 300)

        def arrive_x():
            C._joue(X, 'air', air=True, dur=16)
            vy = 16.0
            while vy > 1.0:
                X.y += vy; X.x += vy * 0.25; vy *= 0.86
                yield 1
            C._plane(X)
        S.act(X, arrive_x())
        for k, h in enumerate(HEROS):
            h.warp(-90 - 46 * k, 110 - 24 * k); h.d = 0.0; h.face = 1; C._joue(h, 'fly', fps=20, air=True)
        eq.cx, eq.cy = X.x, X.y + 60
        eq.on = True; eq.mene()
        D.go(_repose(eq, HEROS, 16))
        C.sujets(X, meneur=X); C.rig.resync(True)
        O.auras()
        kit.sfx(D, 'puissance/vent/vent_continu_05', 0.2, dur=70, fi=1.0, fo=2.0)
        D.ui('big_text', 84, text=F.texte(32), y=H * 0.86, size=62, font='montb', mode='fade', fill='#ffffff', stroke=7, fin=6, fout=10)
        D.mark('ciel'); print(f'  [calage] ciel : image {D.f} (musique {M0 + D.f / FPS:.1f} s)')
        yield 16

        def p_ashura_hanane():
            """#33 : Ashura se téléporte autour de lui, Hanane l'empêche d'anticiper"""
            eq.mene(AS, HN, net=(AS,)); C.sujets(AS, X)
            yield from C.teleport(AS, derriere=X)
            yield from C.combo(AS, X, n=4, pw=1, pw_fin=2, fin='recul')
            yield from O.eclairs_hanane(HN, 2)
            yield from C.teleport(AS, au_dessus=X, ecart=46)
            yield from C.frappe(AS, X, 'coup_de_pied_haut', pw=3, reaction=dict(kind='envol', vx=36, vy=-4), recup=2)
            yield from C.teleport(AS, devant=X)
            yield from C.combo(AS, X, ['griffe', 'combo_poings', 'tranche_chaos'], pw=1, pw_fin=3, blocs=(0,),
                               fin=dict(kind='envol', vx=32, vy=3))
            yield from O.eclairs_hanane(HN, 1, pw=3)
            yield from C.esquive(AS, X, 'griffe_lourde', sens='dos')                       # Chronox frappe dans le vide
            yield from C.contre(AS, X, 'coup_de_pied', pw=3, reaction=dict(kind='envol', vx=42, vy=4), recup=2)

        def p_prison_et_poing():
            """#34–35 : tourbillons de Luna, prise d'Ink, poing d'Erzo par le dessus qui perce son aura"""
            eq.mene(LU, IK, ER)
            C.sujets(X, LU, IK, meneur=X)
            yield from C.attendre(X, maxi=30)
            S.act(LU, O.vole_vers(LU, X.x - 165, X.y + 6, 11)); S.act(IK, O.vole_vers(IK, X.x + 165, X.y + 14, 11))
            S.act(ER, O.vole_vers(ER, X.x - 40, X.y + 250, 14))
            yield 12
            LU.look(X); LU.play('invoque_vortex_de_feu', fps=10, loop='once')
            C.son('puissance/feu/tornade_feu_01', 0.9, at=X, dur=3.6, fo=0.6)
            for k, dx in enumerate((-66, -30, 32, 68)):
                D.fx('r_feu', 104, 'over' if k % 2 else 'under', mode='foyer', x=X.x + dx, y=X.y - 50, l=13, h=150, sol=False,
                     fumee=False, fadein=8, fadeout=10, delay=3 * k)
            decor2.lumiere(D, X.x, X.y, '#ff8a1c', 1.0, 240, 100)
            yield 16
            IK.look(X); IK.pose('psychokinese_aura', 1)                                    # Ink le maintient en l'air
            O.tient(84)
            yield 22
            X.pose('bouclier_ombre', 1)                                                    # il se referme derrière son aura
            bar = D.fx('r_boule', 90, 'over', x=X.x, y=X.y + X.mid, r=31, couleur='chaos', sombre=True, eclairs=2)
            C.son('aura', 0.6, at=X, dur=1.6, fo=0.3)
            yield 12
            C.sujets(ER, X, meneur=ER)

            def perce():
                D.stop_fx(bar, 0); D.flash(4, alpha=0.6)
                D.fx('r_cristal', 44, 'over', mode='eclats', x=X.x, y=X.y + X.mid, n=26, force=8.0, dir=90, ouverture=360, taille=3.0, sol=C.sol)
                D.fx('r_onde', 22, 'under', x=X.x, y=X.y + X.mid, r=300, force=1.0, couleur='rose')
                kit.sfx(D, 'puissance/verre/verre_fracas_01', 0.9); C.son('explosion2', 0.9, at=X)
            O.au_contact(ER, perce)
            yield from C.frappe(ER, X, 'grand_direct', pw=5, ralenti='fort!', recup=3, glisse=40.0,
                                reaction=dict(kind='bas', angle=62, vitesse=27, releve=False))
            D.mark('poing_erzo')

        def p_ping_pong():
            """#36–37 : Hanane le rattrape et le renvoie à Ashura, Ashura à Luna ; explosion de flammes ; Ink écrase les débris"""
            eq.mene(HN, AS, net=(AS,))
            C.sujets(X, HN, meneur=X)
            yield 9
            yield from C.frappe(HN, X, 'attaque_en_boule', pw=4, vite=1.3, recup=1, glisse=40.0,
                                reaction=dict(kind='envol', vx=46, vy=13))
            D.fx('r_eclair', 9, 'over', x=HN.x, y=HN.y + 18, x2=X.x, y2=X.y + X.mid, couleur='vert'); C.son('eclair', 0.7, at=HN)
            dx = 1 if X.x > HN.x else -1
            yield 4
            yield from C.teleport(AS, x=X.x + dx * 170, y=X.y + 40)                         # Ashura l'attend sur sa trajectoire
            C.sujets(X, AS, meneur=AS)
            yield from C.frappe(AS, X, 'coup_de_pied_haut', pw=4, recup=2, reaction=dict(kind='envol', vx=44, vy=-5))
            eq.mene(LU, IK)
            S.act(LU, O.vole_vers(LU, X.x - dx * 400, X.y - 34, 9))                         # … vers Luna
            C.sujets(X, LU, meneur=X)
            yield 9
            C._libere(LU); LU.look(X); LU.play('explosion_feu', fps=11, loop='once')
            yield 3
            C.explosion(LU.x + LU.face * 26, LU.y + 26, 1.6, 'fire')
            kit.sfx(D, 'puissance/feu/boule_de_feu_03', 0.9)
            D.fx('r_feu', 40, 'over', mode='foyer', x=LU.x + LU.face * 30, y=LU.y - 20, l=46, h=120, sol=False, fumee=False)
            C._libere(X); C._pose_touche(X, LU); S.act(X, C._r_envol(X, LU.face, vx=24, vy=6))
            yield 16
            C._pose(LU, 'guard')
            # Ink : tous les débris autour de Chronox, écrasés d'un coup
            S.act(IK, O.vole_vers(IK, X.x + LU.face * 300, X.y + 30, 9))
            C.sujets(X, IK, meneur=X)
            yield from C.attendre(X, IK, maxi=24)
            IK.look(X); IK.pose('pleine_puissance')
            O.tient(44)
            cx, cy = X.x, X.y + X.mid
            kit.sfx(D, 'puissance/vent/aspiration_01', 0.8); C.son('grondement', 0.6, dur=1.4, fo=0.3)
            for k in range(12):                                                            # les débris montent et l'encerclent
                a = math.radians(30 * k)
                D.fx('r_debris', 30, 'over', x=cx + 150 * math.cos(a), y=cy + 105 * math.sin(a) - 60, n=3, force=3.0, dir=90,
                     ouverture=20, g=0.05, sol=C.sol, matiere='beton', taille=4.5)
            yield 26
            IK.play('saisie_psychique_poing', fps=10, loop='once')                         # il serre le poing : tout s'écrase
            for k in range(12):
                a = math.radians(30 * k)
                D.fx('r_debris', 8, 'over', x=cx + 150 * math.cos(a), y=cy + 105 * math.sin(a), n=4, force=19.0,
                     dir=math.degrees(a) + 180.0, ouverture=10, g=0.0, sol=C.sol, matiere='beton', taille=5.0)
            yield 8
            C.explosion(cx, cy, 1.3, 'cyan'); C.son('debris', 0.9, at=cx); kit.sfx(D, 'puissance/debris/eboulis_gravats_01', 0.7)
            D.fx('r_debris', 50, 'over', x=cx, y=cy, n=22, force=7.0, dir=90, ouverture=360, sol=C.sol, matiere='beton', taille=3.6)
            O.eclats(18, 7.0)
            C._libere(X); X.rim = None; C._pose_touche(X, IK)
            S.act(X, C._r_envol(X, -1 if IK.x > X.x else 1, vx=20, vy=-3))
            yield 14

        def p_fissures():
            """#43 : Chronox subit de vrais dégâts, son corps de cristal se fissure"""
            eq.mene(ER, AS, net=(AS,)); C.sujets(ER, X)
            O.au_contact(ER, O.eclats)
            yield from C.ruee(ER, X, 'grand_direct_b', pw=4, reaction=dict(kind='envol', vx=40, vy=3))
            yield from C.teleport(AS, devant=X); C.sujets(AS, X)
            yield from C.combo(AS, X, n=5, pw=2, pw_fin=4, fin=dict(kind='envol', vx=38, vy=-6))
            O.eclats()
            C.sujets(ER, X)
            O.au_contact(ER, lambda: O.eclats(22, 8.0))
            yield from C.ruee(ER, X, 'uppercut_enflamme', pw=5, ralenti='moyen', reaction=dict(kind='haut', hauteur=150))
            yield from C.attendre(X, maxi=40)
            C._libere(X); X.play('recule_blesse', fps=8, loop='once')                      # il regarde son corps fissuré
            D.fx('r_eclair', 30, 'over', attach=X, off=(0, 18), r=15, n=3, couleur='blanc')
            kit.sfx(D, 'puissance/verre/glace_craque_02', 0.9)
            yield 22

        def q_erzo():
            eq.mene(ER); C.sujets(ER, X)
            yield from C.ruee(ER, X, 'grand_direct', pw=4, reaction=dict(kind='envol', vx=52, vy=4))
            yield from C.frappe(ER, X, 'direct_gauche', pw=2, recup=1)                     # il le rattrape en vol
            yield from C.combo(ER, X, ['direct_rapide_b', 'coup_de_pied_avant', 'grand_direct_b'], pw=1, pw_fin=3, blocs=(1,),
                               fin=dict(kind='haut', hauteur=120))
            yield from C.rejoint(ER, X)
            yield from C.frappe(ER, X, 'grand_direct', pw=4, reaction=dict(kind='bas', angle=50, vitesse=30), recup=2)

        def q_luna():
            eq.mene(LU); C.sujets(LU, X)
            yield from C.ruee(LU, X, 'boule_tornade_de_feu', pw=3, reaction=dict(kind='envol', vx=30, vy=5))
            yield from C.combo(LU, X, ['coup_de_pied_croissant_enflamme', 'coup_de_pied_croissant', 'balayage_et_pied_tournoyant_enflamme'],
                               pw=1, pw_fin=3, fin=dict(kind='envol', vx=38, vy=-2))
            yield from C.boules(LU, X, n=3, scheme='fire', pw=2, vitesse=19.0)

        def q_ink():
            eq.mene(IK); C.sujets(IK, X, meneur=X)
            yield from C.attendre(X, maxi=30)
            C._libere(IK); IK.look(X); IK.play('saisie_psychique_poing', fps=8, loop='once')
            O.tient(34)
            d = 1 if X.x > IK.x else -1
            x0, y0 = X.x, X.y
            for (dx, dy, n) in ((d * 180, 80, 9), (d * 40, -90, 8), (d * 230, 10, 9)):     # il le secoue à distance
                xa, ya = X.x, X.y
                C.son('whoosh3', 0.5, at=X)
                for i in range(1, n + 1):
                    u = ease(i / n, 'io'); X.x = xa + (x0 + dx - xa) * u; X.y = ya + (y0 + dy - ya) * u
                    yield 1
                C.effet('onde', X.x, X.y + X.mid, 0.6, 'cyan'); C.rig.coup(d, 0.0, 0.4); C.son('coup3', 0.7, at=X)
            yield 4
            yield from C.frappe(IK, X, 'poussee_psychique', pw=4, reaction=dict(kind='envol', vx=48, vy=3))

        def q_ashura():
            eq.mene(AS, HN, net=(AS,)); C.sujets(AS, X)
            yield from C.teleport(AS, devant=X, ecart=170)
            yield from C.boules(AS, X, n=4, scheme='gold', intervalle=4, vitesse=22.0, pw=2)       # lances du chaos
            yield from C.teleport(AS, derriere=X)
            yield from C.frappe(AS, X, 'tranche_chaos', pw=3, reaction=dict(kind='envol', vx=34, vy=6), recup=2)
            C.sujets(HN, X)
            yield from O.foudre_hanane(HN)
            yield from O.eclairs_hanane(HN, 2)

        def q_hanane():
            """Hanane : vitesse pure ; Chronox finit par la cueillir, Erzo arrive"""
            eq.mene(HN, ER); C.sujets(HN, X)
            yield from O.eclairs_hanane(HN, 3)
            yield from C.esquive(HN, X, 'coup_de_pied_tournant', sens='arriere')           # elle évite le revers
            yield from C.contre(HN, X, 'attaque_en_boule', pw=3, reaction=dict(kind='envol', vx=36, vy=5))
            yield from C.teleport(X, devant=HN)                                            # Chronox riposte
            yield from C.frappe(X, HN, 'griffe_lourde', pw=3, reaction=dict(kind='envol', vx=40, vy=4), recup=2)
            C.sujets(ER, X)
            yield from C.ruee(ER, X, 'coup_de_pied_avant', pw=4, reaction=dict(kind='envol', vx=50, vy=-3))

        def q_duo():
            """Luna et Erzo : rayon de flammes, puis Erzo le cueille en plein vol"""
            eq.mene(LU, ER); C.sujets(LU, X)
            yield from C.attendre(X, maxi=30)
            yield from C.rayon(LU, X, dur=32, scheme='fire', pw=3)
            C.sujets(ER, X)
            yield from C.rejoint(ER, X)
            yield from C.combo_aerien(ER, X, n=4)
            yield from C.frappe(ER, X, 'grand_direct_b', pw=4, reaction=dict(kind='bas', angle=40, vitesse=30), recup=2)

        def q_tous():
            """à la chaîne : un coup chacun, Chronox passe de l'un à l'autre"""
            for h, coup, vx, vy in ((HN, 'attaque_en_boule', 40, 6), (LU, 'coup_de_pied_croissant_enflamme', 38, -5),
                                    (AS, 'coup_de_pied', 42, 4), (ER, 'grand_direct', 54, 0)):
                eq.mene(h, net=(AS,)); C.sujets(h, X)
                if h is AS: yield from C.teleport(AS, devant=X)
                yield from C.ruee(h, X, coup, pw=3, reaction=dict(kind='envol', vx=vx, vy=vy))

        def q_riposte():
            """Chronox rend les coups : il cueille Ashura, bouscule Luna, puis échange à toute vitesse avec Erzo"""
            eq.mene(AS, LU, net=(AS,)); C.sujets(X, AS, meneur=X)
            yield from C.teleport(X, derriere=AS)
            yield from C.frappe(X, AS, 'coup_de_pied_croissant', pw=3, reaction=dict(kind='envol', vx=40, vy=5), recup=2)
            C.sujets(X, LU, meneur=X)
            yield from C.ruee(X, LU, 'griffe_ronde', pw=3, res='block')
            yield from C.combo(X, LU, ['coup_de_poing', 'griffe', 'coup_de_pied_haut'], pw=1, pw_fin=3, blocs=(0,),
                               fin=dict(kind='envol', vx=36, vy=-4))
            eq.mene(ER); C.sujets(ER, X)
            yield from C.ruee(ER, X, 'grand_direct', pw=3, res='block')
            yield from C.rafale(ER, X, dur=64)
            yield from C.frappe(ER, X, 'uppercut_enflamme', pw=4, reaction=dict(kind='haut', hauteur=140), recup=2)

        def q_salve():
            """salve : lances du chaos d'Ashura et boules de feu de Luna en même temps, foudre d'Hanane, Ink le renvoie à Erzo"""
            eq.mene(AS, LU, HN, net=(AS,)); C.sujets(X, AS, LU, meneur=X)
            yield from C.attendre(X, maxi=30)
            S.act(LU, O.vole_vers(LU, X.x + 240, X.y + 30, 9))
            yield from C.teleport(AS, x=X.x - 240, y=X.y + 16)
            t2 = kit.maintenant(D, C.boules(LU, X, n=3, scheme='fire', vitesse=20.0, pw=2))
            yield from C.boules(AS, X, n=4, scheme='gold', intervalle=4, vitesse=22.0, pw=2)
            yield from D.join(t2)
            C.sujets(HN, X)
            yield from O.foudre_hanane(HN, 20)
            eq.mene(IK, ER); C.sujets(IK, X)
            yield from C.frappe(IK, X, 'poussee_psychique', pw=3, reaction=dict(kind='envol', vx=44, vy=0))
            C.sujets(ER, X)
            yield from C.ruee(ER, X, 'grand_direct_b', pw=4, reaction=dict(kind='envol', vx=50, vy=6))

        yield from p_ashura_hanane()
        print(f'  [calage] p_prison : image {D.f}')
        yield from p_prison_et_poing()
        print(f'  [calage] p_ping_pong : image {D.f} ; poing = {D.marks.get("poing_erzo")}')
        yield from p_ping_pong()
        # ---- #38 : le serveur entier est illuminé
        D.flash(6, alpha=0.7)
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('ciel', 'dore'), 0.7)
        C.son('souffle', 0.7)
        yield 16
        D.mark('illumine'); print(f'  [calage] #38 : image {D.f}')

        # ---- #39–42 : Darky et Sasaki, depuis l'école
        C.camera(False); O.niveau(-8.5)
        O.cache(TOUS, True)
        decor2.pose(D, 'cour', lumiere='dore', etat='ruine')
        DK.visible = SK.visible = True
        DK.pose('neutre'); SK.pose('leve_les_yeux_au_ciel'); DK.look(SK); SK.look(DK)
        kit.plan_groupe(D, DK, SK, z=4.4)

        def lumieres(cx, dur):
            """les cinq lumières (et l'ombre violette) qui parcourent le ciel au-dessus d'eux"""
            cols = ['or', 'rose', 'feu', 'cyan', 'vert', 'violet']
            pts = [None] * len(cols)
            for t in range(int(dur)):
                for k, c in enumerate(cols):
                    a = t * (0.105 + 0.012 * k) + k * 1.9
                    x = cx + 170 * math.sin(a * 0.9 + k) + 46 * math.sin(a * 2.3)
                    y = 150 + 32 * math.sin(a * 1.4 + k * 0.7) + 9 * (k % 3)
                    if pts[k]: D.fx('r_trainee', 8, 'under', x=pts[k][0], y=pts[k][1], x2=x, y2=y, l=3.4, couleur=c, alpha=0.9)
                    pts[k] = (x, y)
                    if t % 13 == k * 2: D.fx('r_lueur', 7, 'under', x=x, y=y, r=22, couleur=c, intensite=0.9, sol=False)
                if t % 31 == 12:
                    decor2.lumiere(D, cx, 120, '#ffd890', 0.7, 400, 8); kit.sfx(D, 'puissance/explosions/explosion_lointaine_02', 0.45)
                yield 1
        tl = D.go(lumieres((DK.x + SK.x) / 2, 300), 'fx')
        yield 30
        kit.gros_plan(D, DK)                                                               # gros plans : le sous-titre ne les cache pas
        yield from F.L(40, pose='bras_ouverts_exaspere')
        kit.gros_plan(D, SK)
        yield from F.L(41, pose='explique_main_tendue')
        kit.gros_plan(D, DK)
        yield from F.L(42, pose='main_tendue')
        tl.alive = False
        DK.visible = SK.visible = False

        # ---- retour au ciel : #43
        pose_ciel(D, dore=0.35)
        O.cache(TOUS, False)
        O.niveau(-2.5)
        C.camera(True, coupe=True)
        yield from p_fissures()

        # ---- #44–45 : Evan, sur le toit
        C.camera(False); O.niveau(-8.5)
        O.cache(TOUS, True)
        decor2.pose(D, 'cour', lumiere='dore', etat='toit')
        EV.visible = True; EV.pose('regarde_en_l_air')
        kit.plan_groupe(D, EV, z=5.6)
        D.fx('r_lueur', 200, 'over', x=EV.x + EV.face * 10, y=EV.y + 16, r=30, couleur='or', intensite=0.7, sol=False, pulsation=0.3)
        yield 24
        kit.gros_plan(D, EV)
        yield from F.L(45, pose='poing_leve')
        EV.visible = False

        # ---- la domination continue jusqu'au temps où la musique retombe (219 s)
        pose_ciel(D)
        O.cache(TOUS, False)
        O.niveau(-2.5)
        C.camera(True, coupe=True)
        T = im(218.3)
        for ph in (q_erzo, q_luna, q_ink, q_riposte, q_ashura, q_hanane, q_duo, q_tous, q_salve):
            if D.f > T - 200: break
            f0 = D.f
            yield from ph()
            print(f'  [calage] {ph.__name__} : images {f0}–{D.f}')
        reste = T - D.f
        if reste > 50:
            eq.mene(AS, net=(AS,)); C.sujets(AS, X)
            yield from C.teleport(AS, devant=X)
            yield from C.rafale(AS, X, dur=min(reste - 30, 110))
        reste = T - D.f
        if reste > 40:
            eq.mene(HN); C.sujets(HN, X)
            yield from O.eclairs_hanane(HN, min(4, (reste - 10) // 24))
        print(f'  [calage] fin des relais : image {D.f}')
        yield from attends(218.3, "l'aura de Chronox remonte")

        # ======================================================================== #46–51 : Chronox les rattrape
        D.mark('remonte')
        eq.mene(); C.sujets(X, meneur=X)
        C._libere(X); X.play('cri_pouvoir_vol', fps=8, loop='once')
        yield from C.charge(X, dur=40, scheme='purple', niveau=1.7, pose=False)
        x, y = X.x, X.y + X.mid
        D.fx('r_explosion', 30, 'over', x=x, y=y, r=120, force=1.0, couleur='chaos', sol=C.sol)
        D.fx('r_onde', 26, 'under', x=x, y=y, r=520, force=1.0, couleur='violet')
        C.son('explosion3', 1.0, at=x); C.rig.coup(0.0, 0.3, 1.0)
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('ciel', 'nuit'), 0.5)             # le ciel s'assombrit
        h = X.sh.stand_h * 2.4
        ax = [D.fx('r_aura', 100000, 'under', attach=X, h=h, l=h * 0.42, couleur='chaos', sombre=True, intensite=1.4, eclairs=2)]
        ax[0]['keep'] = True
        C._plane(X)
        yield 14
        # Ink tente de le maintenir : il se libère
        eq.mene(IK, LU); C.sujets(X, IK, meneur=X)
        S.act(IK, O.vole_vers(IK, X.x - 170, X.y + 10, 9))
        yield 10
        IK.look(X); IK.pose('psychokinese_aura', 1)
        tt = O.tient(22, pose=('flotte', 0))
        yield 20
        tt.alive = False; X.rim = None
        X.play('eclat', fps=12, loop='once')
        D.fx('r_onde', 16, 'under', x=X.x, y=X.y + X.mid, r=260, force=1.0, couleur='violet'); C.son('onde', 0.9, at=X)
        C._libere(IK); C._pose_touche(IK, X); S.act(IK, C._r_envol(IK, -1 if IK.x < X.x else 1, vx=44, vy=6))
        yield 10
        # Luna : ses flammes se dispersent avant de le toucher
        S.act(LU, O.vole_vers(LU, X.x + 190, X.y + 4, 8))
        C.sujets(X, LU, meneur=X); C._plane(X); X.look(LU)
        yield 9
        C._libere(LU); LU.look(X); LU.play('lance_boule_de_feu_elan', fps=16, loop='once')
        yield 9
        bx, by = C._bouche(LU)
        D.fx('r_feu', 34, 'over', mode='jet', x=bx, y=by, dir=180.0 if LU.face < 0 else 0.0, l=abs(X.x - bx) * 0.62, largeur=30,
             pousse=8, sol=None, fadeout=16)
        kit.sfx(D, 'puissance/feu/jet_de_flammes_02', 0.9); kit.sfx(D, 'puissance/feu/gresillement_extinction_02', 0.7)
        yield 22
        yield from C.teleport(X, devant=LU)                                                # … et il est déjà sur elle
        yield from C.frappe(X, LU, 'griffe_lourde', pw=4, reaction=dict(kind='envol', vx=50, vy=-8), recup=2)
        # Erzo bloque un coup de Chronox et recule de plusieurs dizaines de mètres
        eq.mene(ER, HN); C.sujets(X, ER, meneur=X)
        yield from C.teleport(X, devant=ER)
        yield from C.frappe(X, ER, 'poussee_energie', pw=5, res='block', pousse=560.0, recup=3)
        C.rig.meneur = ER
        yield 14
        C.camera(False); O.niveau(-7.0)
        gros(ER)
        yield from F.L(50, pose='parle_bouche_ouverte')
        # Hanane tente sa chance : parée, renvoyée
        O.niveau(-3.0)
        C.camera(True, coupe=True); C.sujets(HN, X)
        yield from C.ruee(HN, X, 'attaque_en_boule', pw=3, res='block')
        yield from C.frappe(X, HN, 'coup_de_pied_haut', pw=4, reaction=dict(kind='envol', vx=46, vy=8), recup=2)
        C.rig.meneur = HN
        yield from C.attendre(HN, maxi=40)
        C.camera(False); O.niveau(-7.0)
        gros(HN)
        yield from F.L(51, pose='crie_bras_tendu')

        # ======================================================================== #52–53 : Evan lit le dispositif
        O.niveau(-9.0)
        O.cache(TOUS, True)
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='toit')
        EV.visible = True; EV.pose('tete_baissee')
        kit.plan_groupe(D, EV, z=5.6)
        D.fx('r_lueur', 300, 'over', x=EV.x + EV.face * 10, y=EV.y + 14, r=28, couleur='orange', intensite=0.8, sol=False, pulsation=0.6)
        D.fx('r_lueur', 300, 'under', x=EV.x + 60, y=260, r=150, couleur='violet', intensite=[(0, 0.2), (120, 0.9)], sol=False)
        yield 46
        kit.gros_plan(D, EV)
        yield from F.L(53, pose='tete_baissee')
        yield 26
        F.fin()
        kit.musique(D, MUS, debut_s=M0, db=-3.0, fondu_in=0.8, fondu_out=3.5, cles=O.cles)
        D.mark('fin'); print(f'  [calage] fin : image {D.f} (musique {M0 + D.f / FPS:.1f} s)')
        yield D.N

    D.run(main())
    return D


def _repose(eq, heros, attente):
    """après l'arrivée dans le ciel : les héros reprennent leur vol stationnaire"""
    yield attente
    for h in heros:
        if h not in eq.actifs: eq.plane(h)


def build_juste():
    D = build(185.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 24) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's28', workers=2, fondu=(8, 30))
