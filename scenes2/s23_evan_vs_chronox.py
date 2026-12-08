"""s23 — « Le propriétaire contre le hacker » (film 2, combat 8 : Evan contre Chronox de base), battements #0–63.
La MUSIQUE DE L'UTILISATEUR (assets/music/film2/evan_after_training_vs_chronox.mp3) démarre au battement #8 et dicte la durée :
  0–1,9 s regards (plan à deux) · 1,9–9 : premier échange dans la cour, clash · 9,3 : ils disparaissent (#9, impacts autour de
  l'école) · ~21 : #10 (Ink et Luna en plans de réaction, le combat continue) · 35 : #15 (dans la cour, au-dessus de l'école)
  · 47 : toit (poursuite : homing sur Chronox qui s'envole, Evan retombe sur le toit) · 58,9 : #18 (-> espace)
  ~96 : retour dans la cour (#22, plans de réaction d'Erzo, Hanane, Darky) · 106 : #26 · 116,5 : rayon de suppression (#31)
  138 : lumière bleue (#37) · 156 : flash du Maître · 169 : rayon bleu (#50) · ~177 : explosion à l'horizon (#51), puis la
  musique s'éteint lentement (le vent de la cour reste jusqu'au bout).
Lieux : cour -> toit -> espace (îles-serveurs) -> cour. Ralentis : #10, #18, un smash, #50 (4 en 3 minutes).

  python3 -I scenes2/s23_evan_vs_chronox.py [build | png images…]      -> out/film2/s23.mp4
"""
import os, sys, json, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import kit, film2, combat2, decor2

NOM = 's23'
MUS = 'assets/music/film2/evan_after_training_vs_chronox.mp3'
BEATS = json.load(open(os.path.join(ROOT, MUS.replace('.mp3', '.beats.json'))))['beats']
DEMI = sorted(BEATS + [(a + b) / 2 for a, b in zip(BEATS, BEATS[1:])])
ETAT = 'cratere' if 'cratere' in decor2.info('cour')['etats'] else 'ruine'
COUL = combat2.COUL


class _BusCourt:
    """bus audio presque vide (un coup, une petite voix) dont on ne garde que le segment non nul. kit.mix_audio garde un bus
    PLEINE LONGUEUR par groupe de coups et par voix (83 Mo chacun pour 217 s de scène : plus de 14 Go, processus tué par le
    noyau). Cette classe se comporte comme ce tableau pour les seules opérations que le mixage lui applique (même résultat)."""

    def __array_ufunc__(self, ufunc, method, *inputs, **kw):
        autre = inputs[0] if inputs[1] is self else inputs[1]
        if ufunc is np.add and isinstance(autre, np.ndarray):   # bus_dense + ce bus, ou V += ce bus : ajouté sur place
            autre[self.s0:self.s0 + len(self.seg)] += self.seg
            return autre
        if ufunc is np.multiply: return self.__mul__(autre)
        return NotImplemented

    def __init__(self, n, s0, seg): self.n, self.s0, self.seg = n, s0, seg

    def dense(self):
        d = np.zeros((self.n, 2), np.float32); d[self.s0:self.s0 + len(self.seg)] = self.seg
        return d

    def __array__(self, dtype=None, copy=None): return self.dense()

    def __mul__(self, k):
        if isinstance(k, np.ndarray): return self.dense() * k
        return _BusCourt(self.n, self.s0, self.seg * np.float32(k))
    __rmul__ = __mul__

    def __radd__(self, o):
        if isinstance(o, np.ndarray):
            o[self.s0:self.s0 + len(self.seg)] += self.seg
            return o
        return self.dense()                                     # 0 + bus : début de sum()
    __add__ = __radd__

    def __getitem__(self, sl):
        a, b, _ = sl.indices(self.n)
        out = np.zeros((max(0, b - a), 2), np.float32)
        i0, i1 = max(a, self.s0), min(b, self.s0 + len(self.seg))
        if i1 > i0: out[i0 - a:i1 - a] = self.seg[i0 - self.s0:i1 - self.s0]
        return out


def _bus_leger(events, n, hp=None, _orig=kit._bus):
    if len(events) > 8: return _orig(events, n, hp)
    rs = [r for r in (kit._render_event(e, n, hp) for e in events) if r is not None]
    if not rs: return _BusCourt(n, 0, np.zeros((0, 2), np.float32))
    a = min(r[0] for r in rs); b = max(r[0] + len(r[1]) for r in rs)
    if b - a > n // 4: return _orig(events, n, hp)
    seg = np.zeros((b - a, 2), np.float32)
    for s0, x in rs: seg[s0 - a:s0 - a + len(x)] += x
    return _BusCourt(n, a, seg)


kit._bus = _bus_leger            # contournement local (ce fichier seulement) : voir _BusCourt

_REPLIQUE = kit.replique


def _replique_nom_une_fois(D, perso, texte, *a, **kw):
    """réplique longue découpée en plusieurs cartons par F.L : le nom « Ink: » n'est écrit que sur le PREMIER carton (les
    suivants, qui ne commencent aucune réplique du script, s'affichent sans nom). Contournement local (ce fichier seulement)."""
    debuts = D.kit.get('s23_repliques') or ()
    if debuts and not any(t.startswith(texte) for t in debuts): kw.setdefault('name', '')
    return _REPLIQUE(D, perso, texte, *a, **kw)


kit.replique = _replique_nom_une_fois


def demi(t):
    """demi-temps de la musique le plus proche de t (s)"""
    return min(DEMI, key=lambda b: abs(b - t))


def musique(D, mf):
    """la musique commence à l'image mf (#8) : kit.musique ne sait partir que de l'image 0 -> copie précédée de silence"""
    dst = os.path.join(ROOT, 'out', 'film2', f's23_musique_d{mf}.wav')
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(ROOT, MUS), '-af',
                        f'adelay={int(round(mf * 1000 / 30))}:all=1,apad=pad_dur=30', '-ar', '48000', '-ac', '2', dst], check=True)
    T = lambda t: mf + int(t * 30)
    cles = [(0, -4), (T(9.5), -4), (T(10.5), -2), (T(105), -2), (T(107), -4), (T(116.0), -3), (T(116.7), -1.5), (T(137), -1.5),
            (T(139), -4), (T(154.6), -4), (T(155.4), -9), (T(162.5), -9), (T(163.5), -4), (T(168.6), -3), (T(169.1), -1),
            (T(177.5), -1.5), (T(180.5), -6), (T(186.0), -13), (T(196.0), -70)]      # s'éteint lentement (10 s)
    kit.musique(D, dst, debut_s=0.0, db=-2.0, fondu_in=0.05, fondu_out=0.5, cles=cles,
                credit="musique fournie par l'utilisateur : " + MUS + ' (elle démarre au battement #8)')


def build(duree=250.0):
    D, S = kit.scene(duree, vue='r2:cour:' + ETAT, lumiere='crepuscule')
    F = film2.Film(D, 23)
    D.kit['s23_repliques'] = [b['x'] for b in F.b if b['t'] == 'rep']
    E = F.acteur('Evan', x=120, face=1, pose='neutre_profil')
    X = F.acteur('Chronox', x=186, face=-1, pose='neutre')
    SP = {}
    for nom, x, d, pose in (('Ashura', -700, 10, 'neutre'), ('Ink', -655, 0, 'neutre'), ('Luna', -610, 6, 'neutre_bras_croises'),
                            ('Erzo', -560, 0, 'neutre_garde_profil'), ('Hanane', -515, 8, 'neutre_poings_sur_hanches'),
                            ('Darky', -470, 0, 'neutre')):
        SP[nom] = F.acteur(nom, x=x, face=1, d=d, pose=pose)
    Mt = F.acteur('Le Maître', x=9000, face=-1, pose='neutre'); Mt.visible = False
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    st = dict(mf=0)

    def T(t): return st['mf'] + int(round(t * 30))

    def point(t, nom=''):
        print(f'   · {nom:<22} visé {t:6.2f} s de musique -> {(D.f - st["mf"]) / 30:6.2f} s (image {D.f})')

    def public(v):
        for a in SP.values(): a.visible = v

    def garde_fx(es):
        for e in (es if isinstance(es, (list, tuple)) else [es]):
            if isinstance(e, dict): e['keep'] = True
        return es

    def suite(*gs):
        for g in gs: yield from g

    def reactions(C, *lignes, attente=0):
        """répliques des spectateurs PENDANT le combat (#12–14, #23–25) : à chaque réplique, plan de réaction de 1,3 à 1,7 s sur
        celui qui parle (il suit le combat du regard, on entend les coups hors champ), puis retour à la caméra de combat, qui
        n'a pas cessé de suivre l'action ; sous-titre en haut, au-dessus des têtes. lignes = (n° de battement, persos cadrés,
        pose de celui qui parle, images du plan de réaction)."""
        def g():
            if attente: yield attente
            for i, qui, pose, n in lignes:
                C.camera(False); kit.plan_groupe(D, *[SP[q] for q in qui])
                d = F.bg(i, pos='haut', pose=pose)
                yield min(n, d)
                C.camera(True, coupe=True)
                if d > n: yield d - n
        kit.maintenant(D, g())

    def main():
        for k in range(int(D.N / 660) + 1):                            # vent de la cour EN BOUCLE jusqu'au bout (fichier de 25 s,
            kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.3, f=k * 660, dur=25.0, fi=2.0, fo=2.0)   # fondus enchaînés de 2 s)
        C = combat2.Combat(D, S, E, X, bornes=(-330, 2400))
        C.camera(False)
        jq = C.jusqua
        C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort',
                              'coup_de_pied_haut', 'balayette_glissee', 'rafale_de_poings'],
                coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee', 'coup_de_pied_haut'], lanceur='uppercut_pied_montant',
                smash='coup_en_pique', garde=('garde_bloque', 2), touche=('touche_leger', 1),
                projete=('touche_lourd_assis', 1), a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court',
                course='sprint', saut='saute', chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne',
                derape=('derape', 3), charge='charge_poings_serres', essouffle='pret_poings', scheme='blue')
        C.regle(X, coups_sol=['coup_de_poing', 'coup_de_poing_2', 'coup_court', 'double_paume', 'griffe', 'paume_choc',
                              'coup_de_pied', 'coup_de_pied_haut', 'coup_de_pied_lame'],
                coups_air=['coup_de_pied_aerien', 'coup_de_poing_2', 'griffe'], lanceur='coup_de_pied_haut',
                smash='coup_de_pied_aerien', garde='garde', touche='touche', projete=('projete', 0),
                a_terre=('atterrit_lourd_se_releve', 0), se_releve='atterrit_lourd_se_releve', course='dash', saut='saute',
                chute='tombe', atterrit='atterrit', derape=('dash_arret', 0), charge='charge', rayon='tir_paume',
                essouffle='garde', vol='vol_plane', scheme='purple')

        POOL = [
            lambda: C.combo(E, X, n=4, pw=1, pw_fin=2, blocs=(0, 2), fin='recul'),
            lambda: suite(C.teleport(X, derriere=E), C.esquive(E, X, 'griffe', sens='dos'), C.contre(E, X, 'coup_de_pied_haut', pw=3)),
            lambda: C.combo(X, E, n=5, pw=1, pw_fin=2, blocs=(0, 1, 2, 3), fin='recul'),
            lambda: suite(C.ruee(X, E, 'coup_de_pied_lame', pw=3, res='block'), C.rafale(E, X, dur=34)),
            lambda: suite(C.projection(E, X, 'coup_de_pied', pw=4, vx=36, fin='pieds', ralenti=None), C.attendre(X, maxi=45),
                          C.ruee(E, X, 'crochet_trainee', pw=3, res='block')),
            lambda: C.clash(E, X, 'coup_de_poing_fort', 'paume_choc', pw=3, ralenti=None),
            lambda: suite(C.teleport(E, derriere=X), C.combo(E, X, n=3, pw=2, pw_fin=3, fin='recul')),
        ]
        pi = [0]

        def remplit(img, marge=70):
            """phrases variées (jamais deux fois la même de suite) jusqu'à `marge` images avant l'image `img`"""
            while D.f < img - marge:
                yield from POOL[pi[0] % len(POOL)](); pi[0] += 1

        def cale(t, avance=0, nom=''):
            """échange de coups parés jusqu'au temps musical t (moins `avance` images) : le temps fort tombe juste"""
            n = T(t) - avance - D.f
            if n > 16: yield from C.rafale(E, X, dur=n - 6)
            yield from jq(T(t) - avance)
            point(t, nom)

        def plane():
            C._libere(X); X.rot = 0.0; X.pose('vol_plane', air=True); C.regle(X, vole=True)

        def pose_impact(a, nom):
            an = a.sh.anim(nom); a.pose(nom, int(an.get('contact') or 0), air=True)

        # ================================================================ #0–4 : face à face devant les débris de Metallix
        decor2.degat(D, -250, 'cratere', 90.0); decor2.degat(D, -250, 'brulure', 120.0)
        kit.plan_a_deux(D, E, X)
        X.pose('surpris')
        yield 42
        yield from F.L(1, cadre='gros', pose='surpris')
        yield from F.L(2, cadre='gros', pose='neutre_profil')
        yield from F.L(3, cadre='gros', pose='colere')
        yield from F.L(4, cadre='gros', pose='haussement_epaules', apres='neutre_profil')

        # ================================================================ #5–7 : le poing bloqué d'une main, l'esquive, le ventre
        C.camera(True, coupe=True)
        C.regle(E, garde='tend_la_main')
        yield from C.frappe(X, E, 'coup_de_poing', pw=4, res='block', pousse=0, recup=3)
        for s_ in (-1, 1): C.effet('poussiere', E.x + 14 * s_, 0, 1.8, sens=s_)
        C.effet('onde', E.x, 0, 1.3, sol=True); decor2.choc(D, E.x, 0.0, 0.9); C.son('souffle', 0.8, at=E)
        yield 15
        C.regle(E, garde=('garde_bloque', 2))
        yield from C.esquive(E, X, 'coup_de_poing_2', sens='arriere', dist=20)
        yield from C.contre(E, X, 'coup_de_poing', pw=3, reaction=dict(kind='recul', dist=140, dur=18, poussiere=True))
        yield from C.attendre(X, maxi=30)

        # ================================================================ #8 : LA MUSIQUE DÉMARRE — échange de regards (0–1,9 s)
        st['mf'] = D.f; D.mark('musique'); musique(D, D.f)
        E.look(X); X.look(E)
        C.camera(False); kit.gros_plan(D, X)                            # Chronox se tient le ventre, puis son aura s'embrase
        X.pose('douleur'); E.pose('neutre_profil')
        yield from jq(T(0.45))
        au = garde_fx(C.aura(X, 'purple', 100000, 1.0)); C.son('aura', 0.5, at=X, dur=4.0, fo=1.0)
        X.pose('garde'); decor2.choc(D, X.x, 0.0, 0.4); C.effet('poussiere', X.x, 0, 1.0, sens=1)
        yield from jq(T(1.0))
        kit.gros_plan(D, E)                                              # Evan, lui, se met en garde sans un mot
        E.pose('pret_poings'); C.effet('poussiere', E.x, 0, 0.8, sens=-1)
        yield from jq(T(1.9))
        # ---------------------------------------------------------------- premier échange sur l'intro de la musique (1,9–9 s)
        C.camera(True, coupe=True)
        yield from C.ruee(X, E, 'coup_de_pied_lame', pw=3, res='block')
        yield from C.combo(E, X, coups=['coup_de_poing', 'crochet_trainee', 'coup_de_pied', 'coup_de_poing_fort'], pw=1, pw_fin=2,
                           blocs=(1, 2), fin='recul')
        yield from C.teleport(X, derriere=E)
        yield from C.esquive(E, X, 'paume_choc', sens='arriere')
        yield from cale(8.3, avance=4, nom='clash avant #9')
        yield from C.clash(E, X, 'coup_de_poing_fort', 'paume_choc', pw=4, ralenti=None)
        yield from jq(T(9.3))

        # ================================================================ #9 : ils disparaissent — impacts autour de l'école
        C.camera(False); C.stop(au)
        for a in (E, X):
            C.effet('teleport', a.x, a.y + a.mid, 0.8, a.c2['scheme'], 0.0, pieds=a.y, h=a.sh.stand_h, sens=1)
            C.effet('poussiere', a.x, 0, 1.2, sens=1 if a is X else -1); a.visible = False
        C.son('tp_out', 0.9, at=E); C.son('dash', 0.8, at=X)
        yield 2
        point(9.3, '#9 disparition')
        plans = [(9.45, 60, 1.75), (12.35, 1150, 2.8), (14.05, -1500, 2.6), (15.6, 0, 1.6), (17.1, 130, 3.0)]
        chocs = [(9.9, 330, 210), (10.6, -260, 150), (11.1, 220, 230), (11.6, -60, 330), (12.1, 430, 190), (12.65, 1000, 150),
                 (13.15, 1330, 250), (13.65, 1150, 30), (14.3, -1300, 170), (14.8, -1650, 90), (15.3, -1450, 260), (15.9, -380, 200),
                 (16.2, 300, 300), (16.5, -120, 140), (16.75, 480, 240), (17.25, -120, 240), (17.5, 380, 160), (17.75, -90, 250),
                 (18.0, 180, 200), (18.25, -40, 270), (18.5, 320, 250), (18.75, -150, 180), (19.25, 110, 230)]
        ev = sorted([(t, 'plan', a, b) for t, a, b in plans] + [(demi(t), 'choc', a, b) for t, a, b in chocs])
        for k, (t, quoi, a, b) in enumerate(ev):
            yield from jq(T(t))
            if quoi == 'plan':
                kit.plan_large(D, a, z=b, pieds=0.87)
                continue
            s_ = 1 if k % 2 == 0 else -1
            E.warp(a - 15 * s_, b); X.warp(a + 15 * s_, b); E.look(X); X.look(E)
            pose_impact(E, ('coup_de_poing_2', 'coup_de_pied', 'crochet_trainee')[k % 3])
            pose_impact(X, ('coup_de_pied_haut', 'griffe', 'coup_de_poing')[k % 3])
            E.visible = X.visible = True
            gros = t > 19.0
            C.effet('choc', a, b + 16, 1.8 if gros else 0.9, 'white'); C.effet('onde', a, b + 16, 2.0 if gros else 0.8, 'purple' if k % 2 else 'blue')
            C.effet('etincelles', a, b + 16, 0.7, 'white', 0.0 if s_ > 0 else 180.0)
            C.son('explosion2' if gros else ('coup3' if k % 2 else 'garde_l'), 0.9, at=a)
            kit.impact(D, E if k % 2 else X, X if k % 2 else E, 4 if gros else 3, 'combat à vitesse invisible')
            D.cam.shake(14 if gros else 6, 10 if gros else 5)
            if gros: D.flash(4, alpha=0.6)
            if b < 60: C.effet('poussiere', a, 0, 1.4, sens=s_); C.effet('debris', a, 2, 0.8); decor2.degat(D, a, 'fissure', 40.0)
            yield 3
            E.visible = X.visible = False

        # ================================================================ #10 : Chronox reparaît derrière lui — Evan frappe avant la fin
        yield from jq(T(19.9))
        kit.plan_large(D, 230, z=4.4, pieds=0.82)
        E.warp(220, 96); E.face = 1; E.visible = True; E.play('tombe_bras_ecartes', loop='loop')
        for k in range(1, 9): E.y = 96 * (1 - k / 8.0); (yield 1)
        E.y = 0.0; E.play('atterrit', loop='once'); C.effet('poussiere', E.x, 0, 1.0, sens=1); C.son('atterrit', 0.7, at=E)
        yield 12
        X.warp(E.x - 36, 0); X.face = 1; X.alpha = 0.45; X.visible = True; X.play('apparait', loop='once')
        C.effet('teleport', X.x, X.y + X.mid, 0.8, 'purple', 0.0, pieds=X.y, h=X.sh.stand_h, sens=-1); C.son('tp_in', 0.8, at=X)
        C.camera(True)
        yield 3
        yield from C.frappe(E, X, 'crochet_trainee', pw=4, ralenti='moyen', reaction=dict(kind='envol', vx=34, fin='sol'))
        X.alpha = 1.0
        point(21.0, '#10 frappe')
        reactions(C, (12, ('Ink',), 'bras_croises', 46), (13, ('Ink', 'Luna'), 'bras_croises_regard_de_cote', 40),
                  (14, ('Ink',), 'pointe_du_doigt', 50), attente=22)                     # #11–14 : Ink suit le combat du regard
        yield from C.attendre(X, maxi=80)
        yield from C.ruee(X, E, 'coup_de_pied_lame', pw=3, res='block')
        yield from C.rafale(E, X, dur=40)
        yield from C.teleport(X, derriere=E)
        yield from C.esquive(E, X, 'griffe', sens='dos')
        yield from C.contre(E, X, 'coup_de_pied_haut', pw=3)
        yield from C.combo(E, X, n=5, pw=1, pw_fin=2, blocs=(1, 3), fin='recul')
        yield from C.combo(X, E, coups=['coup_de_poing_2', 'griffe', 'coup_de_pied_haut', 'paume_choc'], pw=1, pw_fin=2,
                           blocs=(0, 1, 2), fin='recul')
        yield from remplit(T(35.0), marge=90)
        yield from cale(35.0, avance=8, nom='#15 vers le ciel')
        # ================================================================ #15 : frappé vers le ciel (au-dessus de l'école), projectiles
        yield from C.lanceur(E, X, pw=4, hauteur=125.0, suit=False)
        yield 12
        plane()
        C.regle(E, touche='tend_la_main')                               # ceux qu'il n'esquive pas, il les dévie d'une main
        yield from C.boules(X, E, n=6, esquives=(0, 1, 3, 4), intervalle=6)
        C.regle(E, touche=('touche_leger', 1))
        # ================================================================ #16–17 : le projectile vers l'école, intercepté
        s_ = 1 if X.x >= E.x else -1
        cx_ = max(-300.0, min(900.0, E.x - s_ * 250))
        X.look(E); X.play('tir_paume', loop='once'); C.son('tir', 0.9, at=X)
        b0 = (X.x - s_ * 14, X.y + 20)
        bal = garde_fx(D.fx('r_boule', 400, 'over', x=b0[0], y=b0[1], r=11.0, couleur='violet', sombre=True))

        def balle():
            for k in range(1, 23):
                u = k / 22.0
                D.fx_set(bal, x=b0[0] + (cx_ + s_ * 14 - b0[0]) * u, y=b0[1] + (20 - b0[1]) * u)
                yield 1
        kit.maintenant(D, balle())
        yield 9
        yield from C.teleport(E, x=cx_, y=0.0)
        E.look(X); E.pose('tend_la_main')
        yield 10
        C.effet('choc', cx_ + s_ * 14, 20, 1.0, 'purple'); C.effet('etincelles', cx_ + s_ * 14, 20, 0.8, 'purple', 0.0 if s_ > 0 else 180.0)
        C.son('garde_l', 0.9, at=E); D.cam.shake(7, 8)
        for k in range(1, 9): D.fx_set(bal, r=11.0 * (1 - k / 8.0) + 0.5); (yield 1)
        D.stop_fx(bal, 1)
        C.camera(False); kit.gros_plan(D, E)
        yield from F.L(17, pose='tend_la_main', apres='pret_poings')
        C.camera(True, coupe=True)
        point(43.0, '#17')
        C.regle(X, vole=False)
        yield from C.ruee(X, E, 'coup_de_pied_aerien', pw=3, res='block')
        yield from C.retombe(X)
        yield from C.esquive(E, X, 'coup_de_pied_tournant', sens='arriere')
        yield from C.contre(E, X, 'coup_de_pied_haut', pw=3)
        yield from remplit(T(47.0), marge=80)
        yield from cale(47.0, avance=8, nom='toit')
        # ---------------------------------------------------------------- LIEU 2 : le toit de l'école (projeté par-dessus le mur)
        yield from C.change_lieu(E, X, 'cour', lumiere='crepuscule', etat='toit', coup='uppercut_pied_montant', x=0.0,
                                 fin='pieds', bornes=(-1100, 1100))
        public(False)
        yield from C.attendre(X, maxi=40)
        yield from C.teleport(E, devant=X)
        yield from C.combo(E, X, coups=['coup_de_pied', 'coup_de_poing_2', 'balayette_glissee', 'coup_de_pied_haut'], pw=1,
                           pw_fin=2, blocs=(1,), fin='recul')
        # ---- poursuite : Chronox s'envole (lui vole), Evan saute et REBONDIT sur lui (homing x3), puis retombe sur le toit
        yield from C.lanceur(E, X, pw=3, hauteur=105.0, suit=False)
        yield 5
        plane()
        yield from C.homing(E, X, n=3, pw=2, fin=dict(kind='bas', angle=52))
        C.regle(X, vole=False)
        yield from C.retombe(E)
        yield from C.attendre(X, maxi=50)
        yield from C.ruee(X, E, 'griffe', pw=3, res='block')
        yield from C.esquive(E, X, 'coup_de_poing', sens='dos')
        yield from remplit(T(58.91), marge=60)                          # phrases variées (pas une longue rafale)
        yield from cale(58.91, avance=6, nom='#18')
        # ================================================================ #18 : le coup de pied qui le projette au sol (58,9 s)
        C.regle(X, vole=False)
        # ---------------------------------------------------------------- LIEU 3 : l'espace des îles-serveurs
        yield from C.change_lieu(E, X, 'espace', lumiere='espace', etat='normal', coup='coup_de_pied', ralenti='fort!', x=0.0,
                                 fin='sol', sol=0.0, haut=90.0, bornes=(-1600, 1600), vx=46.0)
        point(58.91, '#18 coup de pied')
        yield from C.attendre(X, maxi=70)
        yield from C.teleport(E, devant=X, ecart=150)
        # ================================================================ #19 : il se relève, son aura se fissure
        au = garde_fx(C.aura(X, 'purple', 100000, 0.9))
        yield from C.epuise(E, X, dur=0, pose=False)
        for k in range(4):
            C.effet('eclair', X.x, X.y + 18, 0.6, 'white', 90.0 * k); C.effet('etincelles', X.x, X.y + 22, 0.5, 'purple', 45.0 + 90.0 * k)
            C.son('craque', 0.6, at=X); X.flash(3, 0.7)
            yield 9
        C.reprise()
        # ================================================================ #20 : échanges d'abord équilibrés
        yield from C.ruee(X, E, 'coup_de_pied_lame', pw=3, res='block')
        yield from C.rafale(E, X, dur=44, fin='clash')
        yield from C.teleport(X, derriere=E)
        yield from C.frappe(X, E, 'griffe_sombre', pw=3)
        yield from C.combo(X, E, n=4, pw=1, pw_fin=3, blocs=(1, 2), fin='recul')
        yield from C.esquive(E, X, 'coup_de_pied_tournant', sens='dos')
        yield from C.contre(E, X, 'coup_de_poing_fort', pw=3)
        yield from C.projection(X, E, 'double_paume', pw=4, vx=36, fin='pieds', ralenti=None)
        yield from C.attendre(E, maxi=50)
        yield from C.boules(X, E, n=4, esquives=(0, 1, 2, 3))
        yield from C.teleport(E, derriere=X)
        point(78.0, '#21 Evan domine')
        # ================================================================ #21 : puis nettement favorables à Evan
        yield from C.combo(E, X, n=7, pw=1, pw_fin=3, fin='haut')
        yield from C.rejoint(E, X)
        yield from C.combo_aerien(E, X, n=3)
        yield from C.smash(E, X, pw=4, ralenti='moyen')
        yield from C.attendre(X, maxi=60)
        yield from C.homing(E, X, n=3, pw=2, fin='haut')
        yield from C.projection(E, X, 'coup_de_pied', pw=4, vx=42, fin='sol', ralenti=None)
        yield from C.attendre(X, maxi=80)
        yield from C.esquive(E, X, 'coup_de_poing', sens='dos')
        yield from C.combo(E, X, coups=['coup_de_poing_2', 'coup_de_pied_haut', 'coup_de_poing_fort'], pw=2, pw_fin=3, fin='recul')
        yield from remplit(T(93.0), marge=80)
        # ================================================================ #22 : projeté vers une île morte, renvoyé en sens inverse
        yield from C.teleport(E, x=X.x + 46, y=X.y)
        yield from C.projection(E, X, 'crochet_trainee', pw=4, vx=44, fin='sol', ralenti=None)
        yield 5
        yield from C.teleport(E, x=X.x - 250, y=X.y)
        # ---------------------------------------------------------------- LIEU 4 : retour dans la cour
        yield from C.change_lieu(E, X, 'cour', lumiere='crepuscule', etat=ETAT, coup='coup_de_pied_haut', x=700.0, fin='sol',
                                 bornes=(-330, 2400), vx=46.0)
        public(True)
        point(96.0, '#22 retour cour')
        reactions(C, (23, ('Erzo',), 'explique_bras_ouverts', 44), (24, ('Hanane',), 'main_dans_les_cheveux', 46),
                  (25, ('Erzo', 'Hanane', 'Darky'), 'main_tendue', 46), attente=30)    # #23–25 : les gags, plans de réaction
        yield from C.attendre(X, maxi=90)
        yield from C.teleport(E, devant=X, ecart=130)
        yield from C.ruee(X, E, 'griffe', pw=3, res='block')
        yield from C.combo(E, X, n=3, pw=2, pw_fin=3, fin='recul')
        yield from remplit(T(106.0), marge=100)
        if E.x > X.x: yield from C.teleport(E, x=X.x - 60, y=0.0)        # Evan à gauche : le rayon final partira vers l'horizon
        yield from cale(106.0, nom='#26 explosion noire')
        # ================================================================ #26–27 : l'explosion noire, Chronox s'élève
        C.explosion(X.x, X.y + 18, 1.5, 'purple'); D.flash(4, alpha=0.5)
        kit.maintenant(D, C.recule(E, dist=230, dur=18))
        plane()
        for k in range(1, 37): X.y = 130.0 * (1 - (1 - k / 36.0) ** 2); (yield 1)
        C.camera(False); kit.gros_plan(D, X)
        yield from F.L(27, pose='poing_tendu')
        # ================================================================ #28–30 : l'immense sphère noire
        X.pose('invocation_face', air=True); X.look(E)

        def large():
            kit.plan_large(D, (E.x + X.x) / 2, z=3.6, pieds=0.80)
        large()
        sph = garde_fx(D.fx('r_boule', 100000, 'over', x=X.x, y=X.y + 70, r=3.0, couleur='violet', sombre=True, aspire=1))
        C.son('charge', 0.9, at=X); C.son('grondement', 0.7, at=X)

        def grossit(f_fin):
            n = max(20, f_fin - D.f)
            for k in range(1, n + 1):
                D.fx_set(sph, r=3.0 + 41.0 * (k / n) ** 0.7)
                if k % 20 == 0: C.effet('eclair', X.x, X.y + 70, 0.8, 'purple', 37.0 * k); D.cam.shake(3 + 6 * k / n, 12)
                if k % 60 == 30: C.son('eclair', 0.5, at=X)
                yield 1
        kit.maintenant(D, grossit(T(116.5)))
        yield from jq(T(110.6))
        # ---- #29–30 : Ashura et Ink, en plans de réaction (la sphère grossit hors champ, on l'entend)
        kit.plan_groupe(D, SP['Ashura'], SP['Ink'])
        yield from F.L(29, pose='pointe_du_doigt', pos='haut')
        kit.gros_plan(D, SP['Ink'])
        yield from F.L(30, pose='crie', pos='cri', pause=0)
        large()
        # ================================================================ #31 : le rayon de suppression, de plein fouet (116,5 s, sur le temps)
        yield from jq(T(116.5)); point(116.5, '#31 rayon noir')
        C.camera(False)
        ex, sx_, sy_ = E.x, X.x, X.y + 70.0
        mil = (ex + sx_) / 2
        X.play('tir_paume', loop='once')
        ray = garde_fx(D.fx('r_faisceau', 100000, 'over', x0=sx_, y0=sy_, x1=ex, y1=16.0, largeur=30.0, couleur='violet', sombre=True))
        D.fx_set(sph, r=27.0)
        D.flash(5, alpha=0.75); C.explosion(ex, 6, 1.5, 'purple'); D.cam.shake(16, 24)
        C.son('rayon', 1.0, at=ex); C.son('explosion3', 0.9, at=ex)
        decor2.degat(D, ex, 'cratere', 70.0); decor2.lumiere(D, ex, 20, COUL['purple'], 1.2, 420.0, 640)
        E.look(X); E.pose('garde_bloque', 2)
        trou = garde_fx(D.fx('r_boule', 100000, 'over', x=ex, y=20.0, r=10.0, couleur='violet', sombre=True, eclairs=1))
        nom_ui = D.ui('carte', 100000, label='PROPRIÉTAIRE', text='Evan', style='role', pos='hd')

        def chaos(fin_img):
            k = 0
            while D.f < fin_img:
                if k % 14 == 0:
                    C.effet('debris', ex + (k % 3 - 1) * 22, 2, 0.8); C.effet('poussiere', ex, 0, 1.2, sens=1 if k % 28 else -1)
                    D.cam.shake(5, 10)
                if k % 100 == 0: C.son('grondement', 0.6, at=ex); C.son('rayon_arc', 0.5, at=ex)
                k += 1
                yield 1
        kit.maintenant(D, chaos(T(145.8)))
        for k in range(1, 25): D.fx_set(trou, r=10 + 34 * k / 24.0); (yield 1)
        E.visible = False
        # ---- #32–33 : l'image se déforme, le nom d'Evan disparaît de l'interface
        yield from jq(T(119.4))
        kit.plan_large(D, ex, z=5.2, pieds=0.80)
        D.glitch(26, 0.7); D.chroma(7, 26); kit.sfx(D, 'tech/bips/erreur_buzz_jeu_02', 0.5)
        yield 14
        D.ui_off(nom_ui)
        yield from jq(T(121.6))
        F.info('', F.texte(33), style='alerte', pos='centre', dur=96); kit.sfx(D, 'tech/bips/erreur_buzz_jeu_01', 0.7)
        yield from jq(T(125.0))
        # ---- #34–36
        kit.gros_plan(D, SP['Luna'])
        yield from F.L(34, pose='crie_bras_leve', pos='cri')
        yield from jq(T(127.2))
        kit.gros_plan(D, X)
        yield from F.L(36, pose='halte_paume')
        kit.plan_large(D, mil, z=3.4, pieds=0.84)
        decor2.degat(D, ex - 60, 'fissure', 70.0); decor2.degat(D, ex + 50, 'fissure', 60.0)
        # ================================================================ #37 : une lumière bleue dans le rayon (138 s)
        yield from jq(T(138.0)); point(138.0, '#37 lumière bleue')
        kit.plan_large(D, ex, z=6.0, pieds=0.78)
        bleu = garde_fx(D.fx('r_boule', 100000, 'over', x=ex, y=20.0, r=2.0, couleur='bleu'))
        decor2.lumiere(D, ex, 20, COUL['blue'], 1.0, 300.0, 500); C.son('charge', 0.7, at=ex)
        for k in range(1, 61): D.fx_set(bleu, r=2 + 12 * k / 60.0); D.fx_set(trou, r=44 - 14 * k / 60.0); (yield 1)
        # ---- #38–40 : l'interface se réactualise
        yield from jq(T(141.4))
        nom_ui = D.ui('carte', 250, label='PROPRIÉTAIRE', text='Evan', style='role', pos='hd')
        kit.sfx(D, 'tech/bips/bip_appareil_01', 0.6)
        yield 16
        F.info('', F.texte(39), style='ok', pos='haut', dur=132); kit.sfx(D, 'tech/bips/bip_appareil_02', 0.6)
        yield from jq(T(143.8))
        F.info('', F.texte(40), style='ok', pos='haut', slot=1, dur=110); kit.sfx(D, 'tech/bips/bip_appareil_02', 0.6)
        yield from jq(T(146.2))
        # ---- #41 : Evan au milieu du rayon, la main tendue ; le noir devient bleu
        E.visible = True; E.look(X); E.pose('tend_la_main')
        hx, hy = ex + E.face * 13, 20.0
        D.fx_set(ray, x1=hx, y1=hy, largeur=18.0); D.fx_set(trou, x=hx, y=hy, r=7.0); D.fx_set(bleu, x=hx, y=hy, r=6.0)
        kit.plan_large(D, ex + E.face * 10, z=7.5, pieds=0.82)
        for k in range(1, int(T(150.0) - D.f) + 1):
            if k % 8 == 0: C.effet('etincelles', hx, hy, 0.6, 'blue' if k % 16 else 'purple', 20.0 * k)
            D.fx_set(trou, r=max(1.0, 7.0 - k * 0.06)); D.fx_set(bleu, r=6.0 + k * 0.04)
            yield 1
        # ---- #42
        kit.gros_plan(D, X)
        yield from F.L(42, pose='surpris')
        # ---- #43 : il absorbe le rayon, gigantesque sphère bleue
        yield from jq(T(152.0))
        kit.plan_large(D, mil, z=3.4, pieds=0.84)
        E.pose('poing_leve'); C.son('onde', 0.9, at=ex); D.flash(4, alpha=0.4)
        for k in range(1, 61):
            u = k / 60.0
            D.fx_set(ray, x0=sx_ + (hx - sx_) * u, y0=sy_ + (hy - sy_) * u, largeur=18.0 * (1 - 0.6 * u))
            D.fx_set(sph, r=27.0 * (1 - u) + 0.5); D.fx_set(trou, r=max(0.5, 6.0 * (1 - u)))
            D.fx_set(bleu, x=ex, y=20.0 + 78.0 * u, r=10.0 + 52.0 * u)
            yield 1
        D.stop_fx(ray, 2); D.stop_fx(sph, 2); D.stop_fx(trou, 2); X.pose('surpris', air=True)
        decor2.lumiere(D, ex, 98, COUL['blue'], 1.3, 480.0, 500)
        # ================================================================ #44–45 : flash du Maître (156 s)
        yield from jq(T(155.0))
        D.flash(6, alpha=0.9)
        decor2.pose(D, 'memoire', lumiere='espace'); Mt.visible = True
        kit.gros_plan(D, Mt)
        yield from F.L(45, pose='enseigne_main_levee')
        D.flash(6, alpha=0.9)
        decor2.pose(D, 'cour', lumiere='crepuscule', etat=ETAT); Mt.visible = False
        decor2.degat(D, ex, 'cratere', 70.0)
        # ================================================================ #46–49 : « Tiens. »
        yield from jq(T(163.0)); point(163.0, '#47')
        kit.gros_plan(D, E)
        yield from F.L(47)
        s_ = 1 if ex >= X.x else -1                                      # côté d'Evan par rapport à Chronox
        C.effet('teleport', E.x, E.y + E.mid, 0.8, 'blue', 0.0, pieds=E.y, h=E.sh.stand_h, sens=1); C.son('tp_out', 0.8, at=E)
        E.warp(X.x + s_ * 40, X.y); E.look(X); X.look(E); E.pose('tend_la_main', air=True); X.pose('surpris', air=True)
        bx, by = X.x + s_ * 20, X.y + 24.0
        D.fx_set(bleu, x=bx, y=by, r=9.0)
        kit._coupe(D, 'deux', 'face à face en l\'air', (E.x + X.x) / 2, X.y + 21.0, 12.0, X.y + 20.0, None, True, 1.03)
        C.effet('teleport', E.x, E.y + E.mid, 0.8, 'blue', 0.0, pieds=E.y, h=E.sh.stand_h, sens=-1); C.son('tp_in', 0.8, at=E)
        yield 8
        yield from F.L(49, pos='bas')
        n = max(1, T(169.0) - D.f)
        for k in range(1, n + 1): D.fx_set(bleu, r=9.0 + 3.0 * k / n); (yield 1)
        # ================================================================ #50 : l'immense rayon bleu (169 s)
        point(169.0, '#50 rayon bleu')
        d_ = -s_
        kit.plan_large(D, X.x + d_ * 110, z=3.4, pieds=0.84)
        C.ralenti('fort!', at=0)
        rf = garde_fx(D.fx('r_faisceau', 100000, 'over', x0=bx, y0=by, x1=bx + d_ * 2600, y1=by + 420, largeur=40.0, couleur='bleu'))
        D.fx_set(bleu, r=16.0); D.flash(4, alpha=0.7); D.cam.shake(18, 30)
        C.son('rayon', 1.0, at=bx); C.son('explosion3', 1.0, at=bx)
        decor2.lumiere(D, bx, by, COUL['blue'], 0.9, 380.0, 60); decor2.choc(D, bx, 0.0, 1.0)
        kit.impact(D, E, X, 5, 'rayon bleu')
        E.pose('tir_main_energie', 5, air=True); X.pose('touche_lourd', air=True); C.stop(au)
        while D.f < T(171.6): X.x += d_ * 34; X.y += 5.5; (yield 1)
        # ---- Chronox traverse le ciel, emporté par le rayon
        decor2.pose(D, 'ciel', lumiere='crepuscule'); public(False); E.visible = False
        D.stop_fx(bleu, 1)
        X.warp(0.0, 400.0); X.face = -d_
        kit._coupe(D, 'large', 'à travers le ciel', X.x, X.y + 16, 5.0, X.y, None, False, 1.0)
        D.stop_fx(rf, 0)                                                 # dans le ciel, le rayon passe DERRIÈRE Chronox (on le voit)
        rf = garde_fx(D.fx('r_faisceau', 100000, 'under', x0=X.x - d_ * 2400, y0=X.y - 370, x1=X.x - d_ * 8, y1=X.y + 20,
                           largeur=40.0, couleur='bleu'))
        tete = garde_fx(D.fx('r_boule', 100000, 'under', x=X.x, y=X.y + 18, r=12.0, couleur='bleu'))
        n = max(1, T(175.0) - D.f)
        for k in range(1, n + 1):
            u = k / n
            X.x += d_ * 30; X.y += 4.8; X.sx = X.sy = 1.0 - 0.62 * u
            D.fx_set(rf, x0=X.x - d_ * 2400, y0=X.y + 18 - 388, x1=X.x - d_ * 8, y1=X.y + 20, largeur=40.0 * (1 - 0.5 * u))
            D.fx_set(tete, x=X.x - d_ * 14, y=X.y + 18, r=12.0 * (1 - 0.5 * u))
            D.cam.cx = X.x - d_ * 40 * u; D.cam.cy = X.y + 16; D.cam.z = 5.0 - 1.4 * u
            yield 1
        # ================================================================ #51 : explosion à l'horizon
        X.visible = False; D.stop_fx(tete, 1)
        cx_, cy_ = X.x, X.y
        hx_, hy_ = cx_ + d_ * 210, cy_ + 40
        kit._coupe(D, 'large', 'horizon', cx_, cy_, 2.3, cy_, None, True, 1.02)
        D.fx_set(rf, x0=cx_ - d_ * 900, y0=cy_ - 150, x1=hx_, y1=hy_, largeur=12.0)
        yield from jq(T(176.2))
        D.stop_fx(rf, 6)
        yield from jq(T(176.8)); point(176.8, '#51 explosion')
        D.flash(7, alpha=1.0)                                            # éclair plein cadre, bref
        C.explosion(hx_, hy_, 3.0, 'blue')
        D.fx('r_explosion', 64, 'over', x=hx_, y=hy_, r=150.0, force=1.0, couleur='bleu', debris=0)
        D.fx('r_lueur', 80, 'over', x=hx_, y=hy_, r=420.0, couleur='bleu', intensite=1.0, sol=False, fadeout=40)
        for k, rr in enumerate((260.0, 430.0, 640.0)):                   # trois ondes de choc qui balaient le ciel
            D.fx('r_onde', 26 + 8 * k, 'under', x=hx_, y=hy_, r=rr, force=1.0, couleur='bleu', delay=3 * k)
        D.fx('r_poussiere', 110, 'over', x=hx_, y=hy_, n=40, taille=32.0, couleur='blanche', dir=90.0, ouverture=320, vitesse=3.0,
             montee=0.3, alpha=0.45, delay=10)                            # puis la fumée qui s'étale dans le ciel
        D.cam.shake(18, 40); C.son('explosion3', 1.0, at=hx_); C.son('grondement', 0.9, at=hx_)
        kit.impact(D, E, X, 5, "explosion à l'horizon")
        yield from jq(T(178.7))
        # ================================================================ #52–54 : cris de victoire
        decor2.pose(D, 'cour', lumiere='crepuscule', etat=ETAT); public(True)
        decor2.degat(D, ex, 'cratere', 70.0)
        for nom, p in (('Erzo', 'victoire_poing_leve'), ('Hanane', 'victoire_cornes_du_diable'), ('Darky', 'poing_leve'),
                       ('Luna', 'crie_bras_leve')):
            SP[nom].pose(p)
        kit.plan_groupe(D, *SP.values())
        kit.sfx(D, 'ambiance/foule_reactions/acclamations_ados_01', 0.6, dur=4.5, fo=1.2)
        yield 14
        yield from F.L(53, cadre='gros', pos='cri')
        yield from F.L(54, cadre='gros', pos='cri', pose='crie_bras_tendu')
        # ================================================================ #55 : Evan atterrit lentement (fin d'un grand saut)
        lx = 520.0
        E.sx = E.sy = 1.0; E.warp(lx, 230.0); E.face = -1; E.visible = True
        cy_sol = (0.82 - 0.5) * 1080 / 4.4                               # cadre final : plan large, pieds à 82 % de l'image
        kit._coupe(D, 'large', 'Evan se pose', lx, E.y + 22.0, 4.4, 30.0, None, False, 1.0)
        E.pose('saute', 7, air=True)                                     # bras écartés, il redescend (image fixe : il plane)
        kit.sfx(D, 'puissance/vent/souffle_bref_02', 0.45)
        n = 84
        for k in range(1, n + 1):                                        # descente lente qui freine ; la caméra descend avec lui
            u = k / n
            E.y = 230.0 * (1 - u) ** 1.6
            D.cam.cy = max(cy_sol, E.y + 22.0); D.cam.cx = lx - 6.0 * u
            if k % 10 == 0 and E.y < 70: C.effet('poussiere', lx, 0, 0.35 + 0.5 * (1 - E.y / 70.0), sens=0)   # son souffle soulève la poussière
            yield 1
        E.y = 0.0; E.play('atterrit', loop='once')
        C.effet('poussiere', lx - 8, 0, 1.0, sens=-1); C.effet('poussiere', lx + 8, 0, 1.0, sens=1); C.effet('onde', lx, 0, 0.8, sol=True)
        C.son('atterrit', 0.6, at=E); kit.sfx(D, 'puissance/vent/souffle_bref_03', 0.4)
        yield 16
        E.pose('neutre_profil')
        # ================================================================ #56–60 : Luna
        Lu = SP['Luna']
        yield from F.L(56, cadre='gros', pose='surprise_de_face')
        Lu.warp(lx - 330, 0.0); Lu.face = 1
        kit.plan_large(D, lx - 110, z=4.2, pieds=0.82)
        Lu.play('court', loop='loop')
        for k in range(44): Lu.x += 6.2; (yield 1)
        Lu.pose('neutre_bras_croises'); E.look(Lu); Lu.look(E)
        kit.plan_a_deux(D, Lu, E)
        yield from F.L(58, pose='pointe_du_doigt')
        yield from F.L(59, cadre='gros', pose='haussement_epaules')
        yield from F.L(60, cadre='gros', pose='neutre_bras_croises')
        # ================================================================ #61–63 : l'horizon
        E.face = 1
        kit.gros_plan(D, E)
        E.pose('rire_narquois')
        yield 24
        E.pose('neutre_profil')
        yield 26
        yield from F.L(62)
        kit.plan_large(D, lx + 250, z=3.4, pieds=0.84)
        E.pose('main_visiere')
        qx = lx + 460
        col = D.fx('r_faisceau', 400, 'under', x0=qx, y0=0.0, x1=qx, y1=6.0, largeur=26.0, couleur='violet', sombre=True)
        C.son('grondement', 0.9, at=qx); decor2.lumiere(D, qx, 60, COUL['purple'], 1.0, 400.0, 150); D.cam.shake(4, 70)
        for k in range(1, 71): D.fx_set(col, y1=6.0 + 380.0 * (k / 70.0) ** 0.8, largeur=26.0 + 10.0 * k / 70.0); (yield 1)
        C.son('eclair', 0.6, at=qx)
        yield 50
        D.mark('fin'); F.fin(); C.fin()
        yield D.N

    D.run(main())
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(250.0)
    fin = D.marks.get('fin')
    if fin is None:
        kit.avertir(D, 's23 : la scène dépasse la durée prévue (pas de marque « fin »)')
        return D
    print('   ------ seconde passe ------')
    return build((fin + 24) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(8, 22))
