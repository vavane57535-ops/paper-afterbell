"""s20 « Les derniers défenseurs » (#0–69) — cour au crépuscule, siège.
Ink arrive (télékinésie), Combat 7a (Ink + Ashura contre Chronox), Combat 7b (Ink SEUL contre Chronox : cour -> toit -> ciel
-> cour), sphère noire, CLASH télékinésie contre rayon noir, Chaos Control (temps figé), Metallix brise le temps figé, le rayon
engloutit Ink, cratère, Ink derrière Luna, reconstitution au ralenti extrême (silhouette bleue), chaussures rouges.
Musique de l'utilisateur : assets/music/film2/ink_vs_chronox.mp3, de l'image 0 au Chaos Control (128,0 s) où elle s'arrête net.

  python3 -I scenes2/s20_derniers_defenseurs.py [build | png images…]
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2
from engine.director import ease
from engine.moves import sgn
from scenes2.s19_s20_commun import (kit_ink, kit_ashura, kit_chronox, kit_metallix, garde_fx, halo, tir, tk_tient, tk_lance,
                                    tk_plaque, vol, Blocs, combat2_decor)

MUS = 'assets/music/film2/ink_vs_chronox.mp3'


def f(t):
    return int(round(t * 30))


DEBUG = os.environ.get('S20_DEBUG') == '1'
FZ = f(128.0)                      # Chaos Control : la musique s'arrête net, tout se fige


class Fantome:
    """perso LIBRE pendant le temps figé : la simulation est presque à l'arrêt (D.ts = 0), on le pilote à chaque image réelle"""

    def __init__(self, a):
        self.a = a; self.x, self.y, self.face, self.faces, self.vis, self.air = a.x, a.y, a.face, a.faces, a.visible, a.air

    def joue(self, nom, **k):
        self.a.play(nom, **k); self.faces = self.a.faces

    def pose(self, nom, k=0):
        self.a.pose(nom, k); self.faces = self.a.faces

    def applique(self):
        a = self.a
        if a.fps > 0: a.t += a.fps / 30.0 * getattr(a, 'rate', 1.0)
        a._set()
        a.x, a.y, a.face, a.faces, a.visible, a.air = self.x, self.y, self.face, self.faces, self.vis, self.air
        a.px, a.py = a.x, a.y


def build(duree=215.0, quiet=False):
    D, S = kit.scene(duree, vue='r2:cour:siege', lumiere='crepuscule')
    F = film2.Film(D, 20)
    X = F.acteur('Chronox', x=14.0, face=-1)
    H = F.acteur('Hanane', x=-34.0, face=1)
    L = F.acteur('Luna', x=-300.0, face=1)
    Z = F.acteur('Erzo', x=-392.0, face=1)
    M = F.acteur('Metallix', x=-620.0, face=1, cle='metallix2')
    A = F.acteur('Ashura', x=-1500.0, face=1)
    I = F.acteur('Ink', x=-190.0, face=1)
    E = F.acteur('Evan', x=-1900.0, face=1, cle='evan2')
    K = dict(vifs=[], fant=[])
    retards = D.retards = []

    def main():
        kit.musique(D, MUS, debut_s=0.0, db=-3.0, fondu_in=0.15, fondu_out=0.0, cles=[(0, 0.0), (FZ - 1, 0.0), (FZ, -80.0)])
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.22, dur=FZ / 30.0, fi=0.6, fo=0.05)
        C = combat2.Combat(D, S, I, A, X, bornes=(-2500.0, 2500.0))
        kit_ink(C, I); kit_ashura(C, A); kit_chronox(C, X)
        C.inscrit(M); kit_metallix(C, M)
        C.camera(False)
        X.pose('griffe_levee'); H.pose('ko_face_contre_terre'); L.pose('assise_regarde_en_l_air'); Z.pose('assis_epuise')
        M.pose('bras_croises'); A.pose('neutre'); E.visible = False
        I.y = 118.0; I.air = True; I.pose('main_tendue_psychokinese')

        # ------------------------------------------------------------------------------------ outils de la scène
        def cale(t, avance=0, nom=''):
            """attend le temps `t` (secondes de la musique), moins `avance` images ; note les retards"""
            r = D.f - (f(t) - avance)
            if r > 2: retards.append('%s %.2f s : +%d' % (nom, t, r))
            if DEBUG: print('%7.2f %+4d %-22s I %5.0f,%4.0f  A %5.0f,%4.0f  X %5.0f,%4.0f' % (D.f / 30.0, r, nom, I.x, I.y, A.x, A.y, X.x, X.y))
            yield from C.jusqua(f(t) - avance)

        def dit(i, **kw):
            C.camera(False)
            yield from F.L(i, cadre='gros', **kw)

        def combat(*suj, meneur=None):
            if suj: C.sujets(*suj, meneur=meneur)
            C.camera(True, coupe=True)

        def public(v):
            for a in (L, Z, H, M, A): a.visible = v

        def secoue(a, couleur='violet'):
            a.jit = 2.2; D.fx('r_eclair', 8, 'over', x=a.x, y=a.y + 18.0, r=24, n=4, couleur=couleur); C.son('eclair', 0.5, at=a)

        def souffle(a, sc, force=1.0):
            y = a.y + 16.0
            C.effet('onde', a.x, y, force, sc)
            D.fx('r_eclair', 10, 'over', x=a.x, y=y, r=30 + 20 * force, n=6, couleur='cyan' if sc == 'cyan' else 'violet')
            C.son('onde', 0.9, at=a); C.son('explosion1', 0.6, at=a); C.rig.coup(0.0, 1.0, 0.5 * force)

        def repousse(a, de, dist):
            C._libere(a); C._pose(a, 'guard', air=False); a.look(de)
            C.S.act(a, C._r_recul(a, sgn(a.x - de.x) or 1, dist, 10, poussiere=True))

        def flottants(pts=None):
            """débris que la télékinésie d'Ink fait flotter autour du combat (None : ils disparaissent)"""
            Bf = K.get('Bf')
            if Bf is not None:
                for b in Bf.l: C.stop([b['e'], b['gl']], 5)
                Bf.l = []
            if pts:
                Bf = K['Bf'] = Blocs(C, taille=3.0); D.go(Bf.souleve(pts, dur=26), 'fx')

        def salve(images):
            """#10 : les Chaos Spears d'Ashura, redirigées par la télékinésie d'Ink, tombent sur Chronox de tous les côtés"""
            C._libere(A); A.look(X); A.play('chaos_magic_sol', loop='once')
            C._libere(I); I.look(X); I.pose('souleve')
            ctrls = [(-90, 120), (70, 150), (-30, 190), (130, 90), (-150, 60), (0, 210)]
            for k, fr in enumerate(images):
                der = k == len(images) - 1
                D.go(tir(C, A, X, 'lance', depart=(A.x + 12.0 * A.face, A.y + 26.0), ctrl=(X.x + ctrls[k][0], ctrls[k][1]), dur=9,
                         pw=4 if der else 1 + k % 2, res='block' if k == 0 else 'hit',
                         reaction=dict(kind='recul', dist=80.0 if der else 8.0, dur=12 if der else 3, poussiere=der),
                         attente=max(0, fr - 9 - D.f)), 'fx')
            yield from C.jusqua(images[-1] + 3)

        def jete_ecole(d):
            """#15 : Ink est projeté dans la PROFONDEUR, contre la façade de l'école"""
            C._libere(I); I.face = -d; I.play('projete_en_arriere', loop='once', air=True)
            tx = max(-620.0, min(620.0, I.x + d * 240.0)); x0, y0 = I.x, I.y
            C._ruban(I, 20); C.son('whoosh3', 0.8, at=I); C.rig.meneur = I
            for i in range(1, 17):
                u = i / 16.0
                I.x = x0 + (tx - x0) * u; I.y = y0 + (58.0 - y0) * u + 46.0 * math.sin(math.pi * u); I.d = 545.0 * u * u
                yield 1
            I.visible = False
            decor2.degat(D, tx, 'mur', 56.0, 62.0, 560.0)
            C.effet('poussiere', tx, 56.0, 1.3, sens=0, d=540.0); C.effet('debris', tx, 52.0, 1.0, d=540.0)
            C.son('mur', 1.0, at=tx); C.son('puissance/verre/vitre_brisee_01', 0.7, at=tx); C.rig.coup(0.0, 1.0, 0.9)
            K['trou'] = tx

        def sphere_arretee(P, att, retour, pw, res):
            """sphère noire de Chronox : la télékinésie l'arrête en l'air (lueur cyan) puis la lui renvoie"""
            yield att
            x0, y0 = C._bouche(X)
            e = D.fx('r_boule', 900, 'over', x=x0, y=y0, r=7.0, couleur='violet', sombre=True, eclairs=2)
            C.son('tir', 0.6, at=x0)
            for i in range(1, 9):
                u = i / 8.0; D.fx_set(e, x=x0 + (P[0] - x0) * u, y=y0 + (P[1] - y0) * u)
                yield 1
            D.fx('r_lueur', max(4, retour - 6 - D.f), 'over', x=P[0], y=P[1], r=15, couleur='cyan', intensite=0.8, sol=False)
            C.son('puissance/teleportation/magie_resonance_02', 0.4, at=P[0])
            k = 0
            while D.f < retour - 6:
                k += 1; D.fx_set(e, x=P[0] + 0.8 * math.sin(k * 1.9), y=P[1] + 0.8 * math.cos(k * 2.3))
                yield 1
            C.stop([e], 0)
            yield from tir(C, I, X, 'sphere', depart=P, dur=6, pw=pw, res=res,
                           reaction=dict(kind='recul', dist=20.0 + 50.0 * (pw - 2), dur=8, poussiere=True))

        def passes(images):
            """croisements à toute vitesse en plein ciel : ils se frappent au passage, chaque choc sur un temps de la musique"""
            d = sgn(X.x - I.x) or 1
            cx = (I.x + X.x) / 2.0; cy = (I.y + X.y) / 2.0
            P = [(-95 * d, 14), (92 * d, -22), (-72 * d, 52), (84 * d, 40), (-98 * d, -30), (66 * d, 62), (-88 * d, 6)]
            for a in (I, X):
                C._libere(a); C._joue(a, 'fly', air=True); a.rot = 0.0
            ix, iy, xx, xy = I.x, I.y, X.x, X.y
            for i in range(1, 4):
                u = i / 3.0
                I.x = ix + (cx + P[0][0] - ix) * u; I.y = iy + (cy + P[0][1] - iy) * u
                X.x = xx + (cx - P[0][0] - xx) * u; X.y = xy + (cy - P[0][1] - xy) * u
                yield 1
            for k, fr in enumerate(images):
                yield from C.jusqua(fr - 3)
                (ax, ay), (bx, by) = P[k], P[k + 1]
                I.face = sgn(bx - ax) or 1; X.face = -I.face
                C._ruban(I, 8); C._ruban(X, 8); C.son('dash', 0.45, at=cx)
                for i in range(1, 7):
                    u = i / 6.0
                    I.x = cx + ax + (bx - ax) * u; I.y = cy + ay + (by - ay) * u
                    X.x = cx - ax - (bx - ax) * u; X.y = cy - ay - (by - ay) * u
                    if i == 3:
                        mx, my = (I.x + X.x) / 2.0, (I.y + X.y) / 2.0 + 16.0
                        C.effet('choc', mx, my, 0.9, 'cyan' if k % 2 else 'purple', 0.0); C.effet('onde', mx, my, 0.7, 'white')
                        C.effet('etincelles', mx, my, 0.8, 'white', 90.0)
                        C.son('garde' if k % 2 else 'coup3', 0.9, at=mx); C.rig.coup(float(I.face), 0.3, 0.6)
                        kit.impact(D, I if k % 2 else X, X if k % 2 else I, 2, 'croisement en plein ciel')
                    yield 1
                I.look(X); X.look(I)

        def suit(dist=175.0, dur=10):
            """Ink suit le combat en volant et se pose à `dist` de Chronox (qui peut bouger pendant ce temps)"""
            C._libere(I); C._joue(I, 'fly', air=True); C._ruban(I, dur + 4); C.son('dash', 0.5, at=I)
            x0, y0 = I.x, I.y
            for i in range(1, dur + 1):
                u = ease(i / float(dur), 'io'); s = sgn(X.x - x0) or 1
                I.face = s; I.x = x0 + (X.x - s * dist - x0) * u; I.y = y0 + (C.sol - y0) * u
                yield 1
            I.y = C.sol; I.look(X); C._pose(I, 'guard', air=False)

        def cratere(cx):
            for dx, t in ((20, 150.0), (115, 90.0), (-70, 70.0)): decor2.degat(D, cx + dx, 'cratere', t)

        # ============================================================ #0–7 : Ink arrête Chronox, Ashura relève Luna
        kit.plan_groupe(D, X, H)
        K['tient'] = halo(C, X, 470); X.jit = 1.0
        yield from C.jusqua(f(0.81))
        C.son('puissance/teleportation/magie_resonance_01', 0.6, at=X); C.effet('onde', X.x, X.y + 18.0, 0.6, 'cyan'); secoue(X, 'cyan')
        yield from C.jusqua(46)
        yield from F.L(1, cadre='gros')                                    # « Hum ? »
        yield from F.L(3, cadre='gros')                                    # Ink, en l'air, la main tendue
        kit.plan_groupe(D, L, Z)
        yield 8
        yield from C.teleport(A, x=-262.0, y=0.0)                          # #4 : Ashura apparaît près de Luna et la relève
        A.look(L); A.pose('explique_main_tendue')
        yield 12
        L.pose('neutre_bras_croises'); L.look(A); L.jit = 1.0; C.son('combat/pas/pas_dur_01', 0.4, at=L)
        yield 8
        kit.plan_a_deux(D, L, A)
        yield from F.L(5)
        A.pose('neutre')
        yield from F.L(6)
        yield from F.L(7)
        combat(I, X, meneur=X)
        yield from vol(C, I, -112.0, 44.0, dur=12, face=X, pose='main_tendue_aura')
        yield from cale(13.26, 0, 'Chronox force'); secoue(X)
        yield from cale(13.70, 0); secoue(X)
        yield from C.teleport(A, x=I.x - 44.0, y=0.0); A.look(X)
        yield from cale(14.50, 0); secoue(X)

        # ============================================================ #8–17 : Combat 7a — Ink + Ashura contre Chronox
        yield from cale(15.21, 2, 'Ink le lance')
        K['tient']()
        yield from tk_lance(C, I, X, vx=44.0, vy=7.0, fin='pieds')
        C.sujets(A, X, I, meneur=X)
        yield from cale(15.65, 3, 'Ashura le cueille')
        yield from C.teleport(A, devant=X)                                 # Ashura le cueille en plein vol et l'écrase au sol
        yield from C.smash(A, X, 'plongeon_eagle', pw=3, ralenti=None)
        yield from vol(C, I, X.x - 150.0, 0.0, dur=12, face=X)
        yield from C.attendre(X, maxi=45)
        yield from C.ruee(A, X, 'coup_tranchant', pw=2, res='block')        # pour la première fois, Chronox doit se défendre
        yield from C.combo(A, X, n=3, pw=1, pw_fin=2, fin='recul', blocs=(0, 1))
        yield from C.esquive(A, X, 'coup_de_pied', sens='arriere')         # il riposte : Ashura se dérobe d'un bond
        tk_tient(C, I, X, dur=26, leve=8.0)                                # #9 : Ink le fige, les coups d'Ashura passent
        yield 3
        yield from C.combo(A, X, coups=['coup_de_pied_haut', 'coup_tranchant'], pw=2, pw_fin=2, fin='recul')
        yield from C.projection(A, X, 'chaos_upper', pw=4, ralenti=None, vx=26.0, fin='pieds')
        yield from suit(175.0, 14)                                         # Ink suit le combat
        yield from cale(20.90, 12, 'salve')
        yield from salve([f(t) for t in (20.90, 21.06, 21.20, 21.36, 21.50, 21.66)])       # #10–11
        F.bg(12, pos='haut')                                               # Erzo : « ALLEZ ! »
        yield from suit(185.0, 8)
        B = Blocs(C, taille=7.5)                                           # #13 : blocs de terrain soulevés, appuis d'Ashura
        C._libere(I); I.look(X); I.pose('pleine_puissance')
        x0 = X.x
        yield from B.souleve([(x0 - 115, 38), (x0 - 48, 74), (x0 + 52, 98), (x0 + 122, 58)], dur=12)
        for n, (k, coup, res) in enumerate(((1, 'plongeon_eagle', 'block'), (3, 'vrille_coup_de_pied_aerien', 'hit'),
                                            (2, 'plongeon_eagle', 'hit'), (0, 'coup_de_pied_retourne', 'block'))):
            b = B.l[k]
            yield from C.saut(A, x=b['x'], y=b['y'] + 6.0, h=40.0 if n == 0 else 26.0, dur=13 if n == 0 else 8, atterrit=False)
            A.look(X); C.effet('poussiere', b['x'], b['y'] + 4.0, 0.4, sens=0); C.son('atterrit', 0.5, at=A)
            yield 2
            yield from C.frappe(A, X, coup, pw=3 if res == 'hit' else 2, res=res, glisse=9999.0, recup=2,
                                reaction=dict(kind='recul', dist=24.0, dur=7, poussiere=True))
        yield from C.retombe(A)
        yield from cale(24.6, 0, 'riposte Chronox')
        yield from C.esquive(A, X, 'griffe', sens='arriere')              # Chronox riposte : Ashura se dérobe, puis encaisse
        yield from C.combo(X, A, n=3, pw=1, pw_fin=2, fin='recul', blocs=(0,))
        C._libere(I); I.look(X); I.pose('main_tendue_aura')                # Ink lui jette deux des blocs
        for k in (0, 1):
            b = B.l.pop(); C.stop([b['e'], b['gl']], 0)
            D.go(tir(C, I, X, 'bloc', depart=(b['x'], b['y']), dur=7, pw=3, res='block' if k == 0 else 'hit', taille=7.5,
                     reaction=dict(kind='recul', dist=44.0, dur=9, poussiere=True), attente=1 + 9 * k), 'fx')
        yield 20
        yield from C.ruee(A, X, 'coup_de_pied_haut', pw=2, res='block')
        yield from C.rafale(A, X, dur=44)
        yield from cale(28.75, 0, 'Chronox neutralise')                     # #14 : Chronox neutralise la télékinésie
        C._libere(X); X.play('cri_pouvoir', loop='once')
        souffle(X, 'purple', 1.3); repousse(A, X, 64.0); repousse(I, X, 30.0)
        D.go(B.lache(), 'fx')
        yield from cale(29.58, 9, 'Chronox frappe Ashura')
        yield from C.projection(X, A, 'coup_de_pied_tournant', pw=4, ralenti=None, vx=38.0, fin='sol')
        yield 6
        tk_tient(C, I, A, dur=20, leve=0.0, geste='main_tendue_psychokinese', tremble=0.3)   # #15 : Ink rattrape Ashura
        C.sujets(I, X, A, meneur=I)
        yield 10
        yield from C.ruee(X, I, 'griffe', pw=2, res='block')               # Chronox se jette sur Ink : le bouclier psychique tient…
        yield from C.combo(X, I, n=4, pw=1, pw_fin=2, fin='recul', blocs=(0, 1, 2))
        yield from C.esquive(I, X, 'coup_de_pied_lame', sens='arriere')
        yield from cale(32.88, 4, 'Chronox frappe Ink')
        s = 1 if I.x > 0 else -1
        yield from C.teleport(X, x=I.x + 30.0 * s, y=I.y)
        X.look(I)
        yield from C.frappe(X, I, 'paume_choc', pw=4, ralenti='moyen', reaction='aucune')
        yield from jete_ecole(-s)
        C.sujets(X, A, meneur=A)
        C._libere(X); X.look(A); X.pose('regarde_de_haut')
        yield from C.attendre(A, maxi=40)
        C._libere(A); A.look(X); A.pose('garde_basse_apres_releve')
        yield 10
        yield from dit(17)                                                 # « On recommence. »

        # ============================================================ #18–23 : Ink revient, « Recule. », aura cyan
        combat(X, A, I, meneur=A)
        yield from cale(35.55, 12, 'Ink revient')
        tx = K['trou']; I.visible = True; I.face = sgn(X.x - tx) or 1
        C._joue(I, 'fly', air=True); C._ruban(I, 16); C.son('dash', 0.7, at=tx); C.effet('onde', tx, 60.0, 0.8, 'cyan', d=540.0)
        bx = A.x + 46.0 * (sgn(X.x - A.x) or 1); x0, y0 = I.x, I.y
        C.rig.meneur = I
        for i in range(1, 13):
            u = ease(i / 12.0, 'io'); I.x = x0 + (bx - x0) * u; I.y = y0 * (1 - u) + 10.0 * math.sin(math.pi * u); I.d = 545.0 * (1 - u)
            yield 1
        I.d = 0.0; I.y = C.sol; I.look(X); C._pose(I, 'guard', air=False)
        C.effet('poussiere', I.x, C.sol, 0.6, sens=0); C.son('atterrit', 0.6, at=I)
        yield 8
        yield from dit(18); yield from dit(19); yield from dit(20)         # « Non. » « Quoi ? » « Recule. »
        combat(I, X, A, meneur=I)
        C._libere(I); I.pose('accroupi_charge_aura', 3); C.son('charge', 0.7, at=I)
        yield from cale(42.86, 0, 'aura')                                  # #21 : l'aura cyan explose, les débris se soulèvent
        I.pose('pleine_puissance')
        au = C.aura(I, 'cyan', dur=100000, niveau=1.1); K['aura'] = au if isinstance(au, list) else [au]; garde_fx(K['aura'])
        souffle(I, 'cyan', 1.6); D.flash(4, alpha=0.45); combat2_decor(D, 'choc', I.x, C.sol, 0.8)
        repousse(A, I, 46.0); repousse(X, I, 30.0)
        flottants([(I.x + dx, h) for dx, h in ((-170, 30), (-105, 64), (-48, 24), (52, 52), (110, 28), (172, 72), (232, 40), (290, 88))])
        yield 12
        yield from dit(22)                                                 # « Je vais essayer quelque chose. »
        combat(I, X, meneur=I)
        yield from C.teleport(A, x=-262.0, y=0.0)                          # #23 : Ashura se replie auprès de Luna
        A.look(X); A.pose('neutre')

        # ============================================================ #24–25 : Combat 7b — Ink SEUL contre Chronox
        # ---- phase A : la cour
        yield from cale(47.18, 8, '7b ouverture')
        s = sgn(X.x - I.x) or 1
        yield from vol(C, I, X.x - s * 40.0, 78.0, dur=5, face=X)          # zigzag : par-dessus lui…
        yield from vol(C, I, X.x + s * 46.0, 6.0, dur=5, face=X)           # … et dans son dos
        yield from C.frappe(I, X, 'poing_psy', pw=3, reaction=dict(kind='recul', dist=70.0, dur=10, poussiere=True))
        yield from C.combo(I, X, n=4, pw=1, pw_fin=3, fin='haut', vite=1.6, blocs=(1,))
        yield from C.rejoint(I, X)
        yield from C.combo_aerien(I, X, n=3, vite=1.6)
        yield from C.teleport(X, derriere=I)                               # Chronox se dérobe et riposte : bouclier psychique
        yield from C.frappe(X, I, 'griffe', pw=3, res='block', recup=2)
        D.fx('r_lueur', 8, 'over', x=I.x, y=I.y + 16.0, r=30, couleur='cyan', intensite=0.9, sol=False)
        yield from C.smash(X, I, pw=3, ralenti=None)
        yield from C.retombe(X)
        yield from C.attendre(I, maxi=40)
        yield from C.ruee(X, I, 'coup_de_pied', pw=2, res='block')
        yield from C.contre(I, X, 'paume_psy', pw=3, reaction=dict(kind='recul', dist=60.0, dur=9, poussiere=True))
        yield from C.rafale(I, X, dur=34)
        yield from cale(52.38, 12, 'clash')
        yield from C.clash(I, X, 'paume_psy', 'paume_choc', pw=4, ralenti='fort')
        yield from cale(53.87, 6, 'sphères')                               # sphères noires arrêtées en l'air puis renvoyées
        C._libere(X); X.look(I); X.pose('tir_paume', 3)
        C._libere(I); I.look(X); I.pose('main_tendue_aura')
        d = sgn(X.x - I.x) or 1
        for k in range(3):
            D.go(sphere_arretee((I.x + d * (46.0 + 16.0 * k), I.y + 14.0 + 20.0 * k), 7 * k, f(55.8) + 4 * k, 2 if k < 2 else 3,
                                'block' if k == 0 else 'hit'), 'fx')
        yield from C.jusqua(f(55.8) + 20)
        yield from cale(57.14, 2, 'prise')
        tk_tient(C, I, X, dur=70, leve=36.0, tremble=1.0, chute=False)
        public(False); flottants()
        yield from cale(58.6, 9, 'vers le toit')
        yield from C.change_lieu(I, X, 'cour', lumiere='crepuscule', etat='toit', coup='paume_psy', pw=5, x=0.0, haut=70.0,
                                 fin='pieds', bornes=(-1350.0, 1350.0))
        # ---- phase B : le toit (creux de la musique : face-à-face, Chronox rassemble son énergie)
        yield from C.attendre(X, maxi=50)
        d = sgn(X.x - I.x) or 1
        yield from vol(C, I, X.x - d * 150.0, 0.0, dur=14, face=X)
        flottants([(X.x - d * 75.0 + dx, h) for dx, h in ((-150, 34), (-70, 70), (0, 30), (80, 60), (160, 36), (230, 78))])
        X.look(I)
        yield from C.charge(X, dur=60, niveau=0.9)
        yield from cale(64.69, 9, 'ruée Chronox')
        yield from C.ruee(X, I, 'coup_de_pied_lame', pw=3, reaction=dict(kind='recul', dist=56.0, dur=10, poussiere=True))
        yield from C.combo(X, I, n=5, pw=1, pw_fin=2, fin='recul', blocs=(0, 2))
        yield from C.esquive(I, X, 'coup_de_poing', sens='arriere')
        yield from cale(67.06, 9, 'projection Chronox')
        yield from C.projection(X, I, 'coup_de_pied_tournant', pw=4, ralenti=None, vx=36.0, fin='pieds')
        yield from C.attendre(I, maxi=40)
        yield from vol(C, I, X.x - 190.0 * (sgn(X.x - I.x) or 1), 0.0, dur=8, face=X)
        C._libere(I); I.look(X); I.pose('souleve')
        d = sgn(X.x - I.x) or 1
        for k, (dx, h, res, pw) in enumerate(((20, 44, 'rate', 2), (-10, 70, 'block', 2), (34, 90, 'hit', 2), (0, 58, 'hit', 3))):
            C.effet('debris', I.x + d * dx, C.sol + 2.0, 0.4); fr = f(69.43) - 6 * (3 - k)        # le dernier éclat sur le temps fort
            D.go(tir(C, I, X, 'bloc', depart=(I.x + d * dx, h), ctrl=((I.x + X.x) / 2.0, 60.0 + 30.0 * k), dur=8, pw=pw, res=res,
                     cible=(X.x + d * 44.0, 3.0) if res == 'rate' else None,
                     reaction=dict(kind='recul', dist=14.0 + 30.0 * (pw - 2), dur=7, poussiere=True), attente=max(2, fr - 8 - D.f)), 'fx')
        yield from C.jusqua(f(69.43) + 8)
        yield from cale(70.61, 6, 'téléport Chronox')
        yield from C.teleport(X, derriere=I)                               # il surgit dans son dos : Ink le fige sans le regarder
        tk_tient(C, I, X, dur=40, leve=24.0)
        yield 8
        yield from C.boules(I, X, n=4, scheme='cyan', pw=2)
        yield from C.attendre(X, maxi=30)
        yield from tk_plaque(C, I, X, n=3, temps=[f(74.14), f(75.33), f(75.90)])       # plaqué trois fois sur le toit
        yield from C.attendre(X, maxi=50)
        yield from cale(77.67, 8, 'esquive Ink')
        yield from C.esquive(I, X, 'griffe_sombre', sens='dos')
        yield from C.contre(I, X, 'paume_psy', pw=3, reaction=dict(kind='recul', dist=50.0, dur=8, poussiere=True))
        yield from C.combo(I, X, n=3, pw=1, pw_fin=2, fin='recul', vite=1.6)
        # ---- phase C : le ciel
        yield from cale(78.86, 3, 'vers le ciel'); flottants()
        yield from C.change_lieu(I, X, 'ciel', lumiere='crepuscule', coup='poing_psy', pw=5, ralenti='moyen', x=0.0, haut=2000.0,
                                 fin='pieds', sol=-2000.0, bornes=(-6000.0, 6000.0))
        d = sgn(X.x - I.x) or 1
        C._libere(X); X.rot = 0.0; C._joue(X, 'fly', air=True); X.face = -d
        x0, y0 = X.x, X.y
        for i in range(1, 7):
            u = ease(i / 6.0, 'out'); X.x = x0 + d * 100.0 * u; X.y = y0 + 12.0 * u           # il se rétablit en plein ciel
            yield 1
        I.warp(X.x - d * 330.0, X.y + 40.0)
        yield from vol(C, I, X.x - d * 190.0, X.y + 28.0, dur=5, face=X)
        C.sujets(I, X, meneur=I)
        yield from passes([f(t) for t in (79.88, 80.32, 80.62, 81.06, 81.50, 81.94)])
        yield from cale(82.50, 4, 'Chronox ciel 1')
        yield from C.teleport(X, derriere=I)
        yield from C.frappe(X, I, 'coup_de_pied_lame', pw=3, reaction=dict(kind='recul', dist=80.0, dur=9))
        yield from cale(82.97, 5, 'Chronox ciel 2')
        yield from C.frappe(X, I, 'griffe', pw=3, glisse=9999.0, reaction=dict(kind='recul', dist=70.0, dur=8))
        yield from cale(83.85, 2, 'prise ciel')
        tk_tient(C, I, X, dur=18, leve=0.0, chute=False)
        yield from cale(84.43, 4, 'rafale')
        yield from C.rafale(I, X, dur=50, fin='A', coupsA=['poing_psy', 'paume_psy'], coupsB=['griffe', 'coup_de_poing', 'paume_choc'])
        yield from cale(86.19, 6, 'paume Ink')
        yield from C.frappe(I, X, 'paume_psy', pw=3, glisse=9999.0, reaction=dict(kind='recul', dist=130.0, dur=10))
        yield from cale(86.77, 4, 'Chronox ciel 3')
        yield from C.teleport(X, au_dessus=I)
        yield from C.frappe(X, I, 'coup_de_pied_lame', pw=3, reaction=dict(kind='recul', dist=90.0, dur=9))
        yield from cale(87.52, 8, 'croisements 2')
        d = sgn(X.x - I.x) or 1
        yield from vol(C, I, X.x - d * 190.0, X.y + 28.0, dur=4, face=X)
        yield from passes([f(t) for t in (87.52, 87.96, 88.40, 88.84, 89.28)])
        yield from vol(C, I, X.x - 40.0, X.y + 120.0, dur=9, face=X, pose='levitation_aura')   # Ink monte et concentre tout
        C._libere(X); X.look(I); X.pose('tir_paume', 3)
        for k in range(4):                                                 # les tirs de Chronox se brisent sur son aura
            D.go(tir(C, X, I, 'sphere', dur=9, res='rate', cible=(I.x + 26.0 * (k - 1), I.y - 4.0 + 16.0 * k), attente=4 + 12 * k), 'fx')
        souffle(I, 'cyan', 1.0); C.son('charge', 0.8, at=I)
        yield from cale(92.04, 7, 'coup décisif')
        yield from C.change_lieu(I, X, 'cour', lumiere='crepuscule', etat='siege', coup='poing_psy', pw=5, ralenti='fort!', x=100.0,
                                 haut=120.0, vx=30.0, fin='sol', sol=0.0, bornes=(-2500.0, 2500.0))
        # ---- phase D : retour dans la cour, Chronox plaqué au sol puis maintenu en l'air
        public(True)
        I.warp(X.x - 420.0, 150.0)
        yield from C.attendre(X, maxi=45)
        yield from vol(C, I, X.x - 150.0, 44.0, dur=9, face=X, pose='main_tendue_aura')
        yield from cale(95.27, 10, 'plaqué au sol')
        yield from tk_plaque(C, I, X, n=3, h=60.0, dx=12.0, temps=[f(95.27), f(96.29), f(96.73)])
        yield from vol(C, I, X.x - 170.0, 0.0, dur=8, face=X)
        K['tient'] = tk_tient(C, I, X, dur=400, leve=48.0, tremble=1.0, chute=False)
        flottants([(X.x + dx, h) for dx, h in ((-250, 30), (-185, 66), (-120, 26), (-55, 82), (60, 34), (125, 62), (190, 30))])
        yield from cale(98.20, 0); secoue(X)
        yield from cale(99.94, 0); secoue(X)

        # ============================================================ #26–36 : il se libère, sphère noire, CLASH
        yield from cale(100.96, 0, 'Chronox se libère')
        K['tient'](); C._libere(X); X.jit = 0.0; X.play('cri_pouvoir', loop='once', air=True)
        souffle(X, 'purple', 1.6); C.explosion(X.x, X.y + 16.0, 0.5, 'dark')
        C._libere(I); I.y = C.sol; C._pose(I, 'guard', air=False); C.S.act(I, C._r_recul(I, -1, 40.0, 12, poussiere=True))
        yield 14
        X.pose('regarde_de_haut'); X.look(I)
        yield from dit(27)                                                 # « Voilà qui devient intéressant. »
        combat(X, I, meneur=X)
        X.pose('griffe_levee'); X.look(I)                                  # #28 : la sphère noire grossit au-dessus de sa main
        hx = X.x + 5.0 * X.face
        sph = garde_fx(D.fx('r_boule', 100000, 'over', x=hx, y=X.y + 45.0, r=3.0, couleur='violet', sombre=True, eclairs=3))
        C.son('charge', 0.8, at=X); C.son('puissance/electricite/arc_continu_01', 0.45, dur=4.0, fo=0.5)

        def grossit():
            for i in range(1, 141):
                r = 3.0 + 18.0 * ease(i / 140.0, 'out'); D.fx_set(sph, r=r, y=X.y + 42.0 + r)
                if i % 13 == 5:
                    D.fx('r_eclair', 5, 'over', x=hx, y=X.y + 42.0 + r, r=30.0 + r, n=3, couleur='rouge')     # « lignes d'erreur »
                    if i % 26 == 5: D.glitch(2, 0.5)
                yield 1
        tg = D.go(grossit(), 'fx')
        yield 44
        yield from dit(29)                                                 # Ashura : « Ink ! Fais attention ! »
        combat(X, I, meneur=I)
        yield from C.charge(I, dur=26, niveau=1.4)                         # #30 : Ink rassemble toute sa télékinésie
        C._libere(I); I.look(X); I.pose('pleine_puissance')
        yield from cale(109.23, 0, 'rayon noir')                           # #31 : le rayon noir part, les deux forces se heurtent
        tg.alive = False; C.stop([sph], 2)
        X.pose('tir_paume', 3); X.look(I)
        xb, yb = C._bouche(X)

        def paume():
            return I.x + 13.0 * I.face, I.y + 21.0
        xa, ya = paume()
        duel = garde_fx(D.fx('r_duel', 100000, 'over', xa=xa, ya=ya, xb=xb, yb=yb, u=0.96, couleur_a='cyan', couleur_b='sombre',
                             sombre_b=True, largeur=12.0))
        C.son('rayon', 1.0, at=X); C.son('tir', 0.8, at=X)
        for i in range(1, 6):
            D.fx_set(duel, u=0.96 - 0.46 * i / 5.0)
            yield 1
        mx, my = (xa + xb) / 2.0, (ya + yb) / 2.0
        D.flash(5, alpha=0.7); combat2_decor(D, 'choc', mx, C.sol, 1.0); C.rig.coup(-1.0, 0.4, 1.2)
        C.effet('onde', mx, my, 1.8, 'white'); C.son('explosion3', 0.9, at=mx); C.son('onde', 1.0, at=mx)
        CLES = [(109.4, 0.50), (111.85, 0.63), (113.6, 0.52), (116.19, 0.40), (118.5, 0.31), (120.26, 0.25), (122.28, 0.18),
                (124.88, 0.12), (128.0, 0.10)]

        def tient_duel():                                                  # #32 : le rayon noir dévore peu à peu le cyan
            k = 0
            while D.f < FZ - 2:
                t = D.f / 30.0; k += 1
                while len(CLES) > 2 and t > CLES[1][0]: CLES.pop(0)
                (t0, u0), (t1, u1) = CLES[0], CLES[1]
                u = u0 + (u1 - u0) * ease(min(1.0, max(0.0, (t - t0) / (t1 - t0))), 'io') + 0.012 * math.sin(k * 0.9)
                I.x -= 0.05; ax, ay = paume()
                D.fx_set(duel, u=u, xa=ax, ya=ay)
                px, py = ax + (xb - ax) * u, ay + (yb - ay) * u
                if k % 5 == 0: C.effet('etincelles', px, py, 0.7, 'purple' if k % 10 else 'cyan', 180.0 if k % 10 else 0.0)
                if k % 14 == 0:
                    C.rig.coup(-1.0, 0.0, 0.3); C.effet('poussiere', I.x - 8.0, C.sol, 0.5, sens=-1); I.jit = 1.0; X.jit = 0.6
                if k % 80 == 1 and FZ - D.f > 14:
                    dd = min(3.0, (FZ - D.f) / 30.0)
                    C.son('rayon', 0.8, at=px, dur=dd, fo=0.08); C.son('grondement', 0.5, dur=dd, fo=0.08)
                yield 1
            I.jit = X.jit = 0.0
        D.go(tient_duel(), 'fx')
        yield from cale(112.6, 0)
        C.camera(False); kit.gros_plan(D, I)                                # Ink tient
        yield 40
        kit.gros_plan(D, X)                                                # Chronox pousse
        yield 34
        combat(I, X, meneur=I)
        yield from cale(116.6, 0)
        C.camera(False); kit.gros_plan(D, I)
        yield F.bg(33, pos='cri') + 6                                      # « ...Merde ! »
        combat(I, X, meneur=I)
        yield from cale(119.5, 0)
        F.info('', F.texte(35), style='alerte', pos='haut', dur=165)       # ATTAQUE DE SUPPRESSION DÉTECTÉE.
        C.son('tech/alarmes/alarme_piezo_01', 0.3, dur=1.2, fo=0.2); D.glitch(3, 0.6)
        yield from cale(121.3, 0)
        F.carte(36, style='alerte', pos='haut', slot=1, label=F.b[36]['qui'] + '      '); D.glitch(2, 0.5)   # CONTACT DIRECT : FATAL.
        yield from cale(125.3, 0, 'Chaos Control')
        A.pose('charge_poings_serres', 0); A.look(I)
        yield from dit(38, pos='cri')                                      # « CHAOS CONTROL ! »
        combat(I, X, meneur=I)
        yield from cale(128.0, 0, 'tout se fige')

        # ============================================================ #37–47 : le temps figé
        I.jit = X.jit = 0.0
        if DEBUG: print('FIGÉ Ink %.0f, Chronox %.0f/%.0f' % (I.x, X.x, X.y))
        D.flash(4, alpha=0.55); C.son('tp_out', 0.9); C.son('puissance/teleportation/magie_resonance_01', 0.7)
        kit.sfx(D, 'ambiance/coeur/battement_coeur_lent_01', 0.5, dur=12.0, fi=0.5, fo=1.0)        # son étouffé
        g0 = D.post.get('grade'); D.post['grade'] = dict(g0 or {}, sat=0.42)
        etat = dict(fin=False, lache=False)
        gA = Fantome(A); gM = Fantome(M); K['fant'] = [gA, gM]; vifs = K['vifs']

        def vif(e):
            """effet créé pendant le temps figé qui doit vivre en temps réel"""
            if isinstance(e, list): vifs.extend(e)
            elif e is not None: vifs.append(e)
            return e

        def applique():
            while not etat['lache']:
                for g in K['fant']: g.applique()
                dt = 1.0 - D.ts_eff
                for e in vifs:
                    if 't0s' in e: e['t0s'] -= dt
                yield 1

        def temps_fige():
            C.camera(False)
            kit.plan_large(D, (I.x + X.x) / 2.0, z=3.7)                    # tableau figé : rayon, débris, poussière à l'arrêt
            yield 50
            C.sujets(A, meneur=A); C.camera(True, coupe=True)              # #39–40 : seul Ashura bouge, il court vers Ink
            gA.face = 1; gA.joue('court', loop='loop')
            n = 0
            while gA.x < 60.0:
                gA.x += 6.0; n += 1
                if n % 7 == 1: C.son('combat/pas/pas_dur_0%d' % (1 + (n // 7) % 3), 0.45, at=gA.x)
                yield 1
            C.son('puissance/verre/glace_craque_01', 1.0)                  # #41 : un bruit de verre, derrière lui
            gA.pose('freine', 2)
            for i in range(8):
                gA.x += 5.0 * (1.0 - i / 8.0)
                yield 1
            yield 6
            gA.face = -1; gA.pose('surprise')
            yield 18
            C.camera(False); kit.plan_groupe(D, M)                          # #42 : l'espace se fissure autour du bras de Metallix
            fiss = []
            for k in range(7):
                ang = k * 2.4 + 0.5; r0 = 5.0; r1 = 15.0 + 7.0 * (k % 3); bx, by = gM.x + 10.0, gM.y + 30.0
                e = D.fx('r_eclair', 60, 'over', x=bx + r0 * math.cos(ang), y=by + r0 * math.sin(ang), x2=bx + r1 * math.cos(ang),
                         y2=by + r1 * math.sin(ang), couleur='blanc')
                if 't0s' in e: e['t0s'] -= 2.0
                fiss.append(e)
                C.son('puissance/verre/verre_brise_%02d' % (1 + k), 0.5 + 0.05 * k, at=gM.x); M.jit = 1.5
                if k == 1: F.info('', F.texte(43), style='alerte', pos='haut', dur=84)             # ANOMALIE TEMPORELLE DÉTECTÉE.
                if k == 3: gM.pose('menace')
                if k == 5: F.info('', F.texte(44), style='alerte', pos='haut', slot=1, dur=66)     # ADAPTATION EN COURS.
                yield 13 - k
            yield 12
            C.stop(fiss, 0)                                                # #45 : il brise le temps figé autour de lui
            gM.joue('cri_de_puissance', loop='once')
            D.flash(4, alpha=0.7); D.glitch(4, 1.0)
            bx, by = gM.x + 8.0, gM.y + 28.0
            vif(D.fx('r_debris', 44, 'over', x=bx, y=by, n=18, force=6.0, matiere='cristal', taille=2.6, sol=C.sol))
            vif(D.fx('r_onde', 16, 'under', x=bx, y=by, r=120.0, force=0.9, couleur='blanc'))
            C.son('puissance/verre/verre_fracas_01', 1.0, at=gM.x); C.son('puissance/verre/eclats_retombent_01', 0.7, at=gM.x)
            C.son('metal2', 0.6, at=gM.x)
            yield 30
            C.camera(False)
            yield from F.L(46, cadre='gros', voile=False)                  # « Comment...? »
            gA.pose('garde', 0); gA.face = -1
            C.sujets(A, M, meneur=M); C.camera(True, coupe=True)           # #47 : Metallix fond sur lui et le plaque au sol
            gM.face = 1; gM.pose('dash', 2); C.son('dash', 0.9, at=gM.x)
            while gM.x < gA.x - 30.0:
                gM.x = min(gA.x - 30.0, gM.x + 34.0)
                yield 1
            gM.joue('ruee_griffe', loop='once', fps=15)
            yield 4
            gM.x = gA.x - 14.0; gA.x += 14.0; gA.y = 0.0; gA.pose('rebond_au_sol', 5)
            vif(C.effet('choc', gA.x, 8.0, 1.0, 'white', 270.0)); vif(C.effet('poussiere', gA.x, 0.0, 1.0, sens=0))
            vif(C.effet('debris', gA.x, 2.0, 0.9)); decor2.degat(D, gA.x, 'cratere', 30.0)
            C.son('sol', 1.0, at=gA.x); C.son('metal3', 0.8, at=gA.x); C.rig.coup(0.0, -1.0, 1.0)
            kit.impact(D, M, A, 4, 'Metallix plaque Ashura au sol (temps figé)')
            yield 8
            gM.pose('menace'); gM.x = gA.x - 20.0                          # debout au-dessus de lui, il le tient au sol
            yield 26
            etat['fin'] = True; D.ts = 1.0                                 # #48 : le temps reprend
            while not etat['lache']: yield 1

        ta = D.go(applique(), 'real'); D.tasks.remove(ta); D.tasks.insert(0, ta)
        D.go(temps_fige(), 'real')
        D.ts = 0.0
        while not etat['fin']: yield 1
        D.ts = 1.0
        if g0 is None: D.post.pop('grade', None)
        else: D.post['grade'] = g0
        for g in (gA, gM):
            a = g.a; a.warp(g.x, g.y); a.face = g.face; a.faces = g.faces; a.air = g.air; a._set()
        yield 2
        etat['lache'] = True

        # ============================================================ #48–52 : le rayon engloutit Ink, écran blanc, cratère
        combat(I, X, meneur=I)
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.25, dur=70.0, fi=1.0, fo=1.0)
        C.son('rayon', 0.9, at=X, dur=1.0, fo=0.1); C.son('grondement', 0.8, dur=1.5, fo=0.3)
        F.bg(49, pos='cri')                                                # « INK ! »
        I.pose('crie', 1)
        for i in range(1, 15):
            D.fx_set(duel, u=0.10 * (1.0 - i / 14.0)); I.jit = 2.0
            yield 1
        cx = I.x
        D.flash(28, alpha=1.0); I.visible = False; I.jit = 0.0            # #51 : écran blanc
        C.stop([duel] + K['aura'], 0); flottants()
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='cratere' if 'cratere' in decor2.info('cour')['etats'] else 'ruine')
        cratere(cx)
        C.explosion(cx, 14.0, 1.6, 'dark'); C.son('puissance/explosions/explosion_enorme_01', 1.0); C.rig.coup(0.0, 1.0, 1.5)
        yield 8
        C.fin(); C.camera(False)
        kit.plan_large(D, cx + 40.0, z=3.5)                                # #52 : plan large — Ink a disparu, cratère géant
        for dx in (-80, 10, 90): C.effet('poussiere', cx + dx, 8.0, 1.6, sens=0, dur=110)
        X.pose('tend_la_main'); X.look(L)
        y0 = X.y
        for i in range(1, 61):
            X.y = y0 * (1.0 - ease(i / 60.0, 'io'))
            yield 1
        X.y = 0.0; X.air = False; X.pose('neutre')
        yield 24
        L.face = 1; L.pose('main_a_la_bouche'); kit.gros_plan(D, L)        # #53
        yield 38
        Z.pose('choque_assis')
        yield from F.L(54, cadre='gros')                                   # Erzo : « ...Non. »
        kit.plan_large(D, (A.x + M.x) / 2.0, z=8.0); A.jit = 1.5                              # #55 : Ashura immobilisé sous Metallix
        yield 20
        A.jit = 1.5
        yield 22
        X.pose('bras_croises')
        yield from F.L(56, cadre='gros')                                   # « Un fondateur de moins. »

        # ============================================================ #57–62 : Ink, derrière Luna
        I.warp(-352.0, 0.0); I.d = 0.0; I.air = False; I.face = 1; I.pose('genou_a_terre'); I.visible = True
        kit.plan_groupe(D, I, L)
        D.fx('r_trainee', 9, 'over', x=-110.0, y=15.0, x2=-352.0, y2=15.0, l=6.0, couleur='bleu', alpha=0.8, fadeout=1.0)
        C.effet('poussiere', -352.0, 0.0, 0.8, sens=-1); C.son('whoosh3', 0.9, at=-352.0); C.son('glisse', 0.6, at=-352.0)
        yield 26
        yield from F.L(58, cadre='gros')                                   # « Ça, c'était vraiment pas passé loin. »
        L.face = -1; L.pose('sursaut'); L.jit = 1.5                         # #59
        kit.plan_a_deux(D, I, L)
        yield 8
        L.pose('surprise_de_face')
        yield from F.L(60)                                                 # « INK ?! »
        yield from F.L(61, cadre='gros')                                   # Ashura : « Mais comment ?! »
        I.pose('neutre')
        yield from F.L(62, cadre='gros')                                   # « J'en sais rien ! »

        # ============================================================ #63–65 : Metallix analyse — reconstitution
        kit.gros_plan(D, M); C.son('tech/scan/scanner_rapide_01', 0.7)
        D.fx('r_lueur', 34, 'over', x=M.x + 5.0 * M.face, y=M.y + 45.0, r=7, couleur='rouge', intensite=0.9, sol=False)
        yield 38
        D.glitch(4, 1.0); C.son('tech/glitch/interference_hf_01', 0.6, dur=0.7)
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='siege')
        D.post['grade'] = dict(D.post.get('grade') or {}, sat=0.42)        # image « enregistrée » : presque sans couleur
        I.warp(cx, 0.0); I.face = 1; I.pose('crie', 1)
        rep = garde_fx(D.fx('r_duel', 100000, 'over', xa=cx + 13.0, ya=21.0, xb=xb, yb=yb, u=0.16, couleur_a='cyan', couleur_b='sombre',
                            sombre_b=True, largeur=12.0))
        E.visible = True; E.sil = (255, 140, 42); E.warp(cx - 200.0, 0.0); E.face = 1; E.play('sprint', loop='loop')
        E.trail_n = 4; E.trail_alpha = 0.4; E.trail_step = 1
        kit.plan_large(D, cx - 30.0, z=7.0)
        D.ts = 0.11                                                        # #64 : ralenti extrême
        C.son('puissance/grondements/passage_puissant_01', 0.6, rate=0.6)
        for i in range(1, 8):                                              # la silhouette bleue traverse…
            E.x += 26.0; D.fx_set(rep, u=0.16 - 0.012 * i)
            yield 1
        E.face = -1; I.face = -1; I.play('projete_en_arriere', loop='once', air=True)     # … saisit Ink…
        for i in range(1, 8):                                              # … et l'emporte, juste avant le rayon
            E.x -= 30.0; I.x = E.x - 8.0; I.y = 10.0; D.fx_set(rep, u=max(0.0, 0.07 - 0.012 * i))
            yield 1
        D.ts = 1.0
        D.flash(8, alpha=0.9); D.glitch(4, 1.0); C.stop([rep], 0)
        E.visible = False; E.sil = None; E.trail_n = 0
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='cratere' if 'cratere' in decor2.info('cour')['etats'] else 'ruine')
        cratere(cx)
        I.warp(-352.0, 0.0); I.air = False; I.face = 1; I.pose('neutre')
        kit.gros_plan(D, M)
        yield F.carte(65, style='alerte', pos='haut') + 6                   # ANALYSE : DÉPLACEMENT NON MESURABLE.
        yield from F.L(67, cadre='gros')                                   # « Propriétaire du serveur détecté. »

        # ============================================================ #68–69 : des pas… les chaussures rouges
        kit.plan_groupe(D, I, L, Z)
        I.face = -1; L.face = -1
        for k in range(4):
            C.son('combat/pas/pas_dur_0%d' % (1 + k % 3), 0.5 + 0.12 * k)
            yield 14
        E.warp(-806.0, 0.0); E.face = 1; E.visible = True; E.play('marche', loop='loop')
        kit.plan_large(D, -790.0, z=60.0, pieds=0.72)                      # #69 : gros plan des chaussures rouges
        for k in range(40):
            E.x += 0.5
            if k % 13 == 3: C.son('combat/pas/pas_dur_0%d' % (1 + (k // 13) % 3), 0.9)
            yield 1
        E.pose('neutre_profil'); C.son('combat/pas/pas_dur_02', 1.0)
        yield 80
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(215.0)
    fin = D.marks.get('fin')
    if D.retards: print('RETARDS sur la musique :', ' | '.join(D.retards))
    if fin is None: return D
    return build((fin + 34) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's20', workers=2, fondu=(6, 30))
