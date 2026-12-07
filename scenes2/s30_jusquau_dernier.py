"""s30 — « Jusqu'au dernier » (#0–17) : combat 13, les cinq formes ultimes tombent l'une après l'autre face à Chronox cristal
(ciel -> cour), puis Super Evan s'arrête seul dans l'espace.
Musique de l'utilisateur : evan_sacrifice.mp3 depuis 17 s (17–28 très fort, 28–39 moyen, 39–55 très fort, 55–62 calme, piano).

  python3 -I scenes2/s30_jusquau_dernier.py [build | png [images…]]   -> out/film2/s30.mp4
"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
from engine import kit, film2, combat2, decor2
from engine.director import ease
from engine.gfx import W, H
from s28_fondateurs_unis import Combat5, Equipe, Outils, kit_chronox, kit_ultime, coupe_fx, SOL_CIEL

FPS = 30
MUS = 'assets/music/film2/evan_sacrifice.mp3'
M0 = 17.0                      # seconde de la musique à l'image 0


def ciel(D, nuit=0.5):
    decor2.pose(D, 'ciel', lumiere='crepuscule')
    D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('ciel', 'nuit'), float(nuit))


def plan_vol(D, *acts, z=None, marge=0.14):
    """plan de groupe pour des persos EN VOL (kit.plan_groupe suppose les pieds au sol, y = 0)"""
    bs = [kit.bbox(a) for a in acts]
    xl, xr = min(q[0] for q in bs), max(q[1] for q in bs)
    yb, yt = min(min(q[2], q[3]) for q in bs), max(max(q[2], q[3]) for q in bs)
    z = z or min((1 - 2 * marge) * W / max(1.0, xr - xl), 0.55 * H / max(1.0, yt - yb))
    return kit._coupe(D, 'groupe', None, (xl + xr) / 2, (yb + yt) / 2, z, 30.0, None, True, 1.02)


def kit_luna(C, LU):
    C.regle(LU, garde='en_garde', touche='touche', projete=('projetee_en_arriere', 0), a_terre=('a_plat_ventre', 1), se_releve=False,
            course='sprint', chute=('chute_bras_ecartes', 0), charge=('flammes_dans_les_mains_3_4', 4),
            rayon=('lance_boule_de_feu', 5), essouffle='accroupie_de_face_reception', scheme='fire')
    LU.skin = 'burning'
    return kit_ultime(C, LU, 'LU')


def build(duree=52.0):
    D, S = kit.scene(duree, vue='r2:ciel:normal', lumiere='crepuscule')
    ciel(D)
    F = film2.Film(D, 30)
    AS0 = F.acteur('Ashura', x=-40, face=1); X0 = F.acteur('Chronox', x=70, face=-1, cle='chronox')     # le souvenir (#8)
    X = F.acteur('Chronox', x=170, face=-1, cle='chronox2')
    ER = F.acteur('Erzo', x=-30, face=1, cle='hypererzo'); AS = F.acteur('Ashura', x=-92, face=1, cle='superashura')
    LU = F.acteur('Luna', x=-150, face=1); IK = F.acteur('Ink', x=-212, face=1, cle='superink')
    HN = F.acteur('Hanane', x=-270, face=1, cle='superhanane'); EV = F.acteur('Evan', x=0, face=1, cle='superevan')
    F.lie('Chronox', X); F.lie('Ashura', AS)
    HEROS = [ER, AS, LU, IK, HN]
    im = lambda m: int(round((m - M0) * FPS))

    def main():
        C = Combat5(D, S, X, AS, ER, LU, IK, HN, bornes=(-2400, 2400))
        C.aerien = True; C.sol = SOL_CIEL; C.bornes = None
        kit_chronox(C, X, ciel=True)
        for h, q in ((AS, 'AS'), (ER, 'ER'), (IK, 'IK'), (HN, 'HN')): kit_ultime(C, h, q)
        kit_luna(C, LU)
        O = Outils(D, S, C, X, {AS: 'AS', ER: 'ER', LU: 'LU', IK: 'IK', HN: 'HN'})
        eq = Equipe(D, C, X, HEROS)
        for a in (AS0, X0, EV): a.visible = False
        X.warp(128, 322)
        for h, (x, y) in zip(HEROS, ((-10, 312), (-58, 338), (-104, 304), (-152, 334), (-198, 300))):
            h.warp(x, y); h.face = 1; eq.plane(h)
        C._libere(X); X.face = -1; X.play('flotte', fps=8, loop='loop')
        C.camera(False)
        plan_vol(D, *HEROS, X); O.auras(); O.niveau(-3.0)
        kit.sfx(D, 'puissance/vent/vent_continu_03', 0.2, dur=24, fi=0.5, fo=2.0)

        def attends(m, nom, maxi=10 ** 6):
            cible = im(m)
            print(f'  [calage] {nom} : image {D.f}, cible {cible} ({(cible - D.f) / FPS:+.1f} s)')
            k = 0
            while D.f < cible and k < maxi:
                k += 1
                yield 1

        def gros(a, **kw):
            kit.gros_plan(D, a, **kw); O.auras(0.6)                                         # aura allégée : le visage reste lisible
            for b in O.qui:
                for e in (b.c2.get('aura') or []):
                    if e.get('layer') == 'over': D.stop_fx(e, 0)

        def bloc(on):
            C.regle(X, garde=('bouclier_ombre', 1) if on else ('flotte', 0))

        def plus_tard(n, fn):
            def g():
                yield n
                fn()
            D.go(g())

        def chute(h, d, vx=6.0, dur=40):
            """battu : son aura s'éteint, il tombe vers le sol et sort du combat"""
            eq.hors.add(h); eq.actifs.discard(h); O.qui.pop(h, None)
            C.stop(h.c2.get('aura'), 14); h.c2['aura'] = None
            C._libere(h); h.rim = None

            def g():
                C._joue(h, 'air', air=True, dur=dur); h.rot = 0.0
                h.trail_n = 4; h.trail_alpha = 0.35; h.trail_step = 2
                vy = -5.0
                for _ in range(dur):
                    h.x += d * vx; h.y += vy; vy -= 1.1
                    yield 1
                h.visible = False; h.trail_n = 0
            S.act(h, g())

        # ---- #0 : la traînée lumineuse d'Evan, au loin
        def evan_file():
            """Super Evan, très loin : une traînée dorée traverse le ciel au-dessus d'eux et monte vers l'espace"""
            C.son('dash', 0.5); kit.sfx(D, 'puissance/teleportation/magie_scintille_03', 0.5)
            cx, cy, p = -35.0, 322.0, None
            for i in range(56):
                u = i / 55
                x = cx - 430 + 980 * u; y = cy + 62 + 30 * u + 190 * u * u
                if p: D.fx('r_trainee', 18, 'under', x=p[0], y=p[1], x2=x, y2=y, l=4.5, couleur='or', alpha=0.95)
                D.fx('r_lueur', 3, 'under', x=x, y=y, r=26, couleur='or', intensite=1.0, sol=False)
                p = (x, y)
                yield 1
        yield 12
        D.go(evan_file())
        yield 16
        X.face = 1                                                                         # il suit la traînée des yeux
        yield 38
        O.niveau(-8.0)
        gros(X)
        yield from F.L(1, geste='parle_vol', fps=6)
        gros(ER)
        yield from F.L(2, pose='parle_bouche_ouverte', pos='cri')

        # ---- #3 : Erzo fonce ; Chronox bloque son poing et l'envoie vers le sol
        O.niveau(-2.5)
        X.face = -1
        C.camera(True, coupe=True); eq.on = True; eq.mene(ER); C.sujets(ER, X)
        bloc(True)
        yield from C.ruee(ER, X, 'grand_direct', pw=4, res='block')
        yield from C.rafale(ER, X, dur=34)
        yield from C.frappe(ER, X, 'grand_direct_b', pw=3, res='block', recup=1)
        bloc(False)
        yield from C.frappe(X, ER, 'coup_de_pied_haut', pw=5, recup=2, reaction=dict(kind='bas', angle=62, vitesse=30, releve=False))
        # ---- #4 : Ink tente de le rattraper par télékinésie ; Chronox le frappe dans le dos
        eq.mene(IK); C.sujets(ER, IK, meneur=ER)
        yield 9
        C._libere(IK); IK.look(ER); IK.pose('psychokinese_aura', 1)
        C.son('puissance/teleportation/magie_resonance_01', 0.6, at=ER, dur=1.2, fo=0.2)
        C._libere(ER)

        def retenu():
            C._joue(ER, 'air', air=True, dur=60); ER.rot = 0.0
            S.rim(ER, color='#5ff4ff', amt=1.0, light=None, halo=0.8)
            D.fx('r_eclair', 44, 'over', attach=ER, off=(0, 16), r=22, n=3, couleur='cyan')
            vy = -9.0
            while True:
                ER.y += vy; vy *= 0.8; ER.jit = 0.8
                yield 1
        S.act(ER, retenu())
        yield 16
        yield from C.teleport(X, derriere=IK)
        C.sujets(X, IK, meneur=IK)
        di = 1 if IK.x >= X.x else -1
        yield from C.frappe(X, IK, 'griffe_lourde', pw=4, recup=1, reaction=dict(kind='envol', vx=34, vy=-8))
        chute(ER, di, vx=3.0)
        plus_tard(9, lambda: chute(IK, di))
        yield 12

        # ---- #5 : Luna et Hanane combinent leurs attaques ; Chronox traverse leur énergie et les projette à l'opposé
        eq.mene(LU, HN); C.sujets(X, LU, HN, meneur=X)
        S.act(LU, O.vole_vers(LU, X.x - 235, X.y + 8, 9)); S.act(HN, O.vole_vers(HN, X.x + 235, X.y - 4, 9))
        yield 11
        for h in (LU, HN): C._libere(h); h.look(X)
        LU.pose('lance_boule_de_feu', 5); HN.pose('eclair_du_doigt', 1)
        C._libere(X); X.face = -1; X.pose('bouclier_ombre', 1)
        bx, by = C._bouche(LU); hx, hy = C._bouche(HN)
        cx, cy = X.x, X.y + X.mid
        jet = D.fx('r_feu', 60, 'over', mode='jet', x=bx, y=by, dir=0.0, l=abs(cx - bx), largeur=30, pousse=8, sol=None)
        ec = D.fx('r_eclair', 60, 'over', x=hx, y=hy, x2=cx, y2=cy, couleur='vert', branches=3, epaisseur=0.8)
        bar = D.fx('r_boule', 60, 'over', x=cx, y=cy, r=33, couleur='chaos', sombre=True, eclairs=2)
        kit.sfx(D, 'puissance/feu/jet_de_flammes_01', 0.9); C.son('puissance/electricite/decharge_tesla_01', 0.9, at=HN)
        for i in range(24):
            if i % 6 == 0:
                C.effet('etincelles', cx, cy, 0.6, 'green' if i % 12 else 'fire', 90.0, spread=360); C.rig.coup(0.0, 0.0, 0.3)
            yield 1
        C._joue(X, 'fly', fps=20, air=True); C.son('dash', 0.7, at=X)                       # il remonte le jet de flammes
        x0, x1 = X.x, LU.x + 50
        for i in range(1, 9):
            X.x = x0 + (x1 - x0) * ease(i / 8, 'in')
            D.fx_set(ec, x2=X.x, y2=X.y + X.mid); D.fx_set(bar, x=X.x, y=X.y + X.mid)
            yield 1
        D.stop_fx(jet, 3); D.stop_fx(ec, 0); D.stop_fx(bar, 2)
        yield from C.frappe(X, LU, 'griffe_lourde', pw=4, recup=1, reaction=dict(kind='envol', vx=44, vy=6))
        plus_tard(10, lambda: chute(LU, -1))
        C.sujets(X, HN, meneur=X)
        yield from C.ruee(X, HN, 'coup_de_pied_tournant', pw=4, reaction=dict(kind='envol', vx=44, vy=-5))
        plus_tard(10, lambda: chute(HN, 1))
        C.rig.meneur = HN
        yield 16

        # ---- #6–7 : il ne reste qu'Ashura ; plusieurs coups, puis un coup violent dans le ventre
        eq.mene(AS, net=(AS,)); C.sujets(X, AS, meneur=X)
        C._plane(X)
        yield from attends(30.7, 'Ashura revient', maxi=60)
        yield from C.teleport(AS, devant=X)
        C.sujets(AS, X)
        yield from C.combo(AS, X, n=4, pw=1, pw_fin=2, fin='recul', blocs=(1,))
        yield from C.teleport(AS, derriere=X)
        yield from C.frappe(AS, X, 'coup_de_pied_haut', pw=3, recup=1, reaction=dict(kind='flotte', dx=8, dy=0, tenue=4))
        yield from C.combo(AS, X, ['griffe', 'combo_poings_2'], pw=1, pw_fin=2, fin='recul', blocs=(0,))
        yield from C.esquive(X, AS, 'tranche_chaos', sens='dos')
        yield from C.contre(X, AS, 'coup_de_poing_2', pw=5, ralenti='fort!', reaction=dict(kind='flotte', dx=6, dy=0, tenue=34))
        D.mark('ventre'); print(f'  [calage] coup dans le ventre : image {D.f} (musique {M0 + D.f / FPS:.1f} s)')

        # ---- #8 : le souvenir — sa première rencontre avec le hacker, dans la neige. Cette fois il refuse de tomber.
        C.camera(False); O.niveau(-9.0)
        D.flash(10, alpha=0.95)
        O.cache([AS, X], True)
        decor2.pose(D, 'snowdin', lumiere='neige')
        AS0.visible = X0.visible = True
        AS0.warp(-34, 0); AS0.face = 1; AS0.pose('a_terre_sur_le_dos'); X0.warp(46, 0); X0.face = -1; X0.pose('regarde_de_haut')
        kit.plan_groupe(D, AS0, X0, z=5.2)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_03', 0.5)
        yield 32
        D.flash(10, alpha=0.95)
        AS0.visible = X0.visible = False
        ciel(D)
        O.cache([AS, X], False)
        C._libere(AS); AS.pose('touche', 1)
        gros(AS)
        yield 10
        yield from F.L(9, pose='garde_prete')

        # ---- #10 : Chronox l'attrape par le cou et le projette au sol
        O.niveau(-2.0)
        C.camera(True, coupe=True); C.sujets(X, AS, meneur=X)
        bloc(True)                                                                         # il frappe encore : tout est paré
        yield from C.ruee(AS, X, 'coup_de_poing', pw=3, res='block')
        yield from C.frappe(AS, X, 'griffe', pw=2, res='block', recup=1)
        yield from C.frappe(AS, X, 'coup_de_pied', pw=3, res='block', recup=1)
        bloc(False)
        C._libere(X); C._libere(AS)
        d = 1 if AS.x >= X.x else -1
        X.face = d; AS.face = -d
        X.pose('poussee_energie', 2); AS.pose('touche', 1)
        lr, lh = X.sh.lead_point(X.gk, X.faces, X.air)
        C.son('coup3', 0.9, at=AS); C.rig.coup(d, 0.0, 0.6); C.effet('onde', AS.x, AS.y + AS.mid, 0.5, 'purple')
        i = 0
        while i < 26 or (D.f < im(40.2) and i < 48):
            i += 1
            AS.x = X.x + d * (lr + 5); AS.y = X.y + lh - AS.mid * 1.5 + min(i, 12) * 0.8; AS.jit = 0.9
            yield 1
        X.play('tranche_verticale', fps=16, loop='once'); C.son('whoosh3', 0.8, at=X)
        yield 4
        C.rig.coup(0.0, -1.0, 0.8); C.son('coup4', 1.0, at=AS)
        S.act(AS, C._r_bas(AS, d, vitesse=34, angle=74, releve=False))
        C.sujets(X, AS, meneur=AS)
        yield 8
        # coupe dans le mouvement : la cour de l'école
        coupe_fx(D)
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        decor2.degat(D, 40, 'cratere', 150)
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('cour', 'orage', 'ruine'), 0.4)
        C.aerien = False; C.sol = 0.0; C.bornes = (-2400, 2400)
        kit_chronox(C, X); eq.on = False
        for h, x in ((ER, -640), (IK, -450), (LU, 390), (HN, 570)):                         # les quatre autres, déjà à terre
            C._libere(h); h.visible = True; h.d = 0.0; h.rot = 0.0; h.trail_n = 0; h.rim = None
            h.warp(x, 0); h.face = 1 if x < 0 else -1; C._pose(h, 'down')
        C._libere(AS); AS.warp(40, 340)
        S.act(AS, C._r_bas(AS, -1, vitesse=30, angle=74, rebond=True, releve=False))
        C._libere(X); X.warp(150, 520); X.face = -1; X.play('flotte', fps=8, loop='loop')
        C.sujets(AS, meneur=AS); C.rig.resync(True); O.auras()
        yield 13
        print(f'  [calage] écrasement au sol : image ~{D.f} (musique {M0 + D.f / FPS:.1f} s ; pic de la musique à 41 s)')
        yield from C.attendre(AS, maxi=60)
        X.warp(AS.x + 165, 520)

        def descend():
            y0 = X.y
            for k in range(1, 41):
                X.y = y0 + (32.0 - y0) * ease(k / 40, 'io')
                yield 1
        S.act(X, descend())
        C.sujets(AS, X, meneur=AS)
        yield 42
        C.camera(False); O.niveau(-8.0)
        gros(X)
        yield from F.L(11, geste='parle_vol', fps=6)
        kit.plan_groupe(D, AS, X); O.auras()                                               # #12 : il se relève péniblement
        C._libere(AS); AS.look(X); AS.play('se_releve_genou', fps=6, loop='once')
        kit.sfx(D, 'puissance/debris/eboulis_gravats_01', 0.4)
        yield 36
        gros(AS)
        yield from F.L(13, pose='garde_prete')
        # ---- #14 : il charge une nouvelle attaque
        O.niveau(-2.0)
        kit.plan_groupe(D, AS, X); O.auras()
        reste = im(49.9) - D.f
        print(f'  [calage] charge d\'Ashura : image {D.f}, {reste / FPS:.1f} s avant la retombée de la musique (50 s)')
        decor2.choc(D, AS.x, 0, 0.8, rayon=600); C.son('grondement', 0.7, dur=1.6, fo=0.4)
        yield from C.charge(AS, dur=max(30, min(reste, 80)), scheme='gold', niveau=1.9)
        D.flash(14, alpha=1.0)

        # ---- #15–17 : l'espace ; Evan s'arrête au milieu du vide
        coupe_fx(D)
        for a in list(O.qui): C.stop(a.c2.get('aura'), 0); a.c2['aura'] = None
        O.qui.clear()
        for a in HEROS + [X]: a.visible = False
        O.auras()
        O.niveau(-1.0, rampe=30)
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        EV.visible = True; EV.d = 0.0; EV.face = 1; EV.warp(0, 0); EV.pose('vol_immobile')
        kit._coupe(D, 'large', None, 0.0, EV.y + 22.0, 4.2, 30.0, None, True, 1.02)
        h = EV.sh.stand_h * 1.7
        ae = D.fx('r_aura', 100000, 'under', attach=EV, h=h, l=h * 0.4, couleur='or', intensite=1.0); ae['keep'] = True
        EV.play('vol_horizontal', fps=12, loop='loop'); EV.trail_n = 6; EV.trail_alpha = 0.45; EV.trail_step = 1
        n = 190
        for k in range(n + 1):
            EV.x = -480.0 * (1.0 - ease(k / n, 'out'))
            if k == n - 30: EV.trail_n = 0
            yield 1
        EV.pose('vol_immobile')                                                            # #16 : il s'arrête
        yield 60
        kit.gros_plan(D, EV)
        ae = D.fx('r_aura', 100000, 'under', attach=EV, h=h, l=h * 0.4, couleur='or', intensite=0.8)
        yield from attends(61.3, 'fin (la musique se tait)')
        F.fin()
        kit.musique(D, MUS, debut_s=M0, db=-3.0, fondu_in=0.3, fondu_out=3.0, cles=O.cles)
        D.mark('fin'); print(f'  [calage] fin : image {D.f} (musique {M0 + D.f / FPS:.1f} s)')
        yield D.N

    D.run(main())
    return D


def build_juste():
    D = build(52.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 20) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's30', workers=2, fondu=(8, 60))
