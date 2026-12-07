"""s22 — « Super Metallix contre Evan » (film 2), battements #0–42 : une démonstration de supériorité, pas un échange.
Evan (normal, sans aura) traverse la cour au pas, UN PAS PAR TEMPS de la musique (155 BPM), sans jamais changer de rythme ni se
retourner. Super Metallix se rue, semble le traverser ; les impacts surgissent ensuite du vide sur les temps martelés de la
musique (44,9–51,1 s), le replay au ralenti (#28) montre la multitude de frappes pendant l'unique passage, le noyau se fissure,
explosion dorée (63,5 s) derrière Evan — puis la musique se coupe net : silence du script (#33), il ne reste que ses pas.
Musique : assets/music/evan_erzo_vs_metallix_3m32.wav (celle de l'utilisateur contre Metallix dans le film 1).

  python3 -I scenes2/s22_super_metallix.py [build | png images…]      -> out/film2/s22.mp4
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import kit, film2, combat2, decor2

NOM = 's22'
MUS = 'assets/music/evan_erzo_vs_metallix_3m32.wav'
PAS = 30 * 60.0 / 155.0            # un temps de la musique = un pas d'Evan (11,6 images)
I23 = int(round(42.2 * 30))        # #23 commence quand la musique se met à marteler (42,2 s) ; 1er impact 7 temps après (44,9 s)
ETAT = 'cratere' if 'cratere' in decor2.info('cour')['etats'] else 'ruine'
COUL = combat2.COUL
V = 0.62                           # vitesse de marche (unités / image)
MARCHE = 'marche_2'                # marche calme, bras détendus (8 images = 2 pas)
KIT_SM = dict(coups_sol=['coup_de_poing', 'coup_de_pied'], coups_air=['uppercut_saute'], lanceur='uppercut_saute',
              smash='coup_de_pied_plongeant', garde='garde', touche='touche', projete='projete', a_terre=('ko_assis', 0),
              se_releve='atterrit', course='dash', saut='vol_stationnaire', chute='vol_stationnaire', atterrit='atterrit',
              derape=('dash_au_sol', 0), charge='charge', rayon='tir_canon_bras', essouffle='a_genoux', vol='vol_avant',
              matiere='metal', scheme='gold')


def build(duree=112.0, lead=0, xc=600.0):
    D, S = kit.scene(duree, vue='r2:cour:' + ETAT, lumiere='crepuscule')
    F = film2.Film(D, 22)
    E = F.acteur('Evan', x=-900, face=1, pose='neutre_profil')
    X = F.acteur('Chronox', x=xc, face=-1, pose='bras_croises')
    M = F.acteur('Metallix', x=xc + 70, face=-1, cle='metallix2', pose='idle')
    SP = {}
    for nom, x, d, pose in (('Ashura', -1180, 10, 'neutre'), ('Ink', -1140, 0, 'neutre'), ('Luna', -1100, 6, 'neutre_bras_croises'),
                            ('Erzo', -1055, 0, 'neutre_garde_profil'), ('Hanane', -1010, 8, 'neutre_poings_sur_hanches'),
                            ('Darky', -970, 0, 'neutre')):
        SP[nom] = F.acteur(nom, x=x, face=1, d=d, pose=pose)
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    st = dict(m24=I23 + 81, xr=0.0)
    walk = dict(on=False, x=-900.0, trk=None, vol=0.5, k=None)
    REF = (I23 + 81) % PAS
    FPSM = 8 * 30.0 / (2 * PAS)

    def tb(b): return st['m24'] + int(round(b * PAS))          # image du temps b (b = 0 : 1er impact, 44,91 s de musique)

    def marche_on():
        walk['on'] = True; E.face = 1; E.y = 0.0; E.x = walk['x']; E.visible = True
        E.play(MARCHE, fps=FPSM, loop='loop', start=(((D.f - REF) / (2 * PAS)) % 1.0) * 8)

    def marcheur():
        """Evan marche : vitesse constante, un pas (et son bruit) par temps de la musique ; la caméra de suivi le cadre"""
        while True:
            if walk['on']:
                walk['x'] += V; E.x = walk['x']
                k = int((D.f - REF) // PAS)
                if k != walk['k']:
                    walk['k'] = k
                    kit.sfx(D, 'combat/pas/pas_dur_0%d' % (1 + k % 4), walk['vol'])
            t = walk['trk']
            if t:
                z = t['z'](D.f) if callable(t['z']) else t['z']
                D.cam.z = z; D.cam.cx = E.x - (t['sx'] - 0.5) * kit.W / z; D.cam.cy = t['y'] - (0.5 - t['sy']) * kit.H / z
            yield 1

    def suivi(z, sx=0.45, sy=0.80, y=0.0, plan='large', label=None):
        """coupe sur un plan qui SUIT Evan (il est à sx de la largeur ; le point y monde est à sy de la hauteur)"""
        z0 = z(D.f) if callable(z) else z
        kit._coupe(D, plan, label, E.x - (sx - 0.5) * kit.W / z0, y - (0.5 - sy) * kit.H / z0, z0, 30.0, None, False, 1.0)
        walk['trk'] = dict(z=z, sx=sx, sy=sy, y=y)
        if plan == 'gros': D.kit['sx_parle'] = sx; D.kit['cadre'] = E

    def gp(a, **kw):
        walk['trk'] = None
        return kit.gros_plan(D, a, **kw)

    def main():
        fvent = st['m24'] + int(round(56 * PAS))
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.3, dur=min(80.0, fvent / 30.0), fi=0.6, fo=0.2)
        C = combat2.Combat(D, S, E, M, bornes=(-2500, 2500))
        C.camera(False); C.matiere = 'metal'
        jq = C.jusqua
        C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort',
                              'coup_de_pied_haut'],
                coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], lanceur='uppercut_pied_montant',
                smash='coup_en_pique', garde=('garde_bloque', 2), touche=('touche_leger', 1),
                projete=('touche_lourd_assis', 1), a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court',
                course='sprint', saut='saute', chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne',
                derape=('derape', 3), charge='charge_poings_serres', essouffle='pret_poings', scheme='blue')
        C.regle(M, coups_sol=['coup_de_poing', 'coup_de_pied'], coups_air=['coup_de_pied_vole'], lanceur='uppercut',
                smash='coup_de_pied_plongeant', garde='garde', touche='touche', projete='projete', a_terre=('projete', 1),
                se_releve='se_releve', course='court', saut='decolle', chute='tombe', atterrit='atterrit',
                derape=('atterrit', 0), charge='charge', rayon='tir_canon_bras', essouffle='a_genoux', vol='vol_avant',
                matiere='metal', scheme='red')

        def pre_de(mv, vite):
            m = S.move_def(E, mv)
            return max(1, int(round(m['contact'] * 30.0 / (m['fps'] * vite))))

        # ================================================================ #0 : Evan avance tranquillement
        kit.maintenant(D, marcheur()); marche_on()
        suivi(3.5, sx=0.62)
        yield max(20, 100 + lead)
        # ---- #1–3 : les membres n'en reviennent pas
        gp(SP['Erzo']); yield from F.L(1, pose='neutre_3_4_calme')
        gp(SP['Luna']); yield from F.L(2, pose='surprise_de_face')
        gp(SP['Ink']); yield from F.L(3, pose='reflexion')
        # ---- #4–8 : la joute verbale (Evan parle sans s'arrêter de marcher)
        gp(X); X.pose('bras_croises')
        yield 50
        yield from F.L(5, pose='main_hanche')
        suivi(20.0, sx=0.40, sy=0.13, y=31.0, plan='gros'); yield from F.L(6)
        gp(X); yield from F.L(7, pose='bras_croises')
        suivi(20.0, sx=0.40, sy=0.13, y=31.0, plan='gros'); yield from F.L(8)
        # ---- #9–12 : « Metallix. »
        gp(X); X.pose('ricane_main_visage')
        yield 36
        yield from F.L(10, pose='main_hanche')
        walk['trk'] = None; kit.plan_large(D, xc - 20, z=5.0, pieds=0.80)
        M.play('marche', fps=12, loop='loop'); C.son('whoosh1', 0.4, at=M)
        for k in range(80): M.x -= 2.25; (yield 1)
        M.pose('idle')
        yield 12
        gp(X); yield from F.L(12, pose='poing_tendu', apres='bras_croises')
        # ================================================================ #13 : mode Super, l'explosion dorée traverse la cour
        D.mark('i13')
        kit.plan_large(D, M.x, z=5.2, pieds=0.80)
        au = yield from C.transformation(M, dur=44, scheme='gold', change=lambda: C.devient(M, 'supermetallix', **KIT_SM), ralenti=False)
        for e in (au if isinstance(au, (list, tuple)) else [au]):
            if isinstance(e, dict): e['keep'] = True
        M.pose('pose_de_combat'); M.face = -1
        D.flash(5, alpha=0.7); C.effet('onde', M.x, 24, 2.6, 'gold'); C.son('souffle', 0.9, at=M)
        yield 24
        # ---- #14–15 : Evan continue de marcher ; Luna crie (en fond)
        suivi(4.6, sx=0.42)
        C.effet('vent', E.x + 60, 20, 1.2, 'gold', 180.0); C.effet('poussiere', E.x + 95, 0, 0.7, sens=-1)
        decor2.lumiere(D, E.x + 80, 30, COUL['gold'], 0.8, 300.0, 24)
        yield 20
        kit.maintenant(D, F.L(15, pos='haut'))
        yield 74
        # ================================================================ #16–18 : la ruée — il semble le traverser
        suivi(3.5, sx=0.45)
        yield 8
        M.look(E); M.pose('dash'); M.y = 5.0; M.trail_n = 5
        C.son('dash', 1.0, at=M); C.son('whoosh3', 0.9, at=M); C.effet('poussiere', M.x, 0, 1.6, sens=1); decor2.choc(D, M.x, 0.0, 0.8)
        x0, n = M.x, 13
        passe = False
        for k in range(1, n + 1):
            M.x = x0 + (walk['x'] - 60 - x0) * k / n
            if not passe and M.x <= walk['x'] + 20:
                passe = True; st['xr'] = walk['x']
                D.flash(2, alpha=0.45); C.effet('onde', E.x, 18, 1.0, 'gold'); C.son('whoosh2', 0.8, at=E); E.trail_n = 3
            yield 1
        E.trail_n = 0
        M.pose('dash_au_sol', 1); M.y = 0.0; C.son('glisse', 0.7, at=M); C.effet('poussiere', M.x, 0, 1.4, sens=-1)
        for k in range(1, 9): M.x -= 5.0 * (1 - k / 9.0); (yield 1)
        M.trail_n = 0; M.pose('idle')
        yield 40
        # ================================================================ #19–22 : « ... » · erreurs · il regarde ses mains
        gp(M, taille=0.95)
        kit.maintenant(D, F.L(19))
        yield 14
        F.info('Metallix', F.texte(20), style='alerte', pos='haut', dur=78); kit.sfx(D, 'tech/bips/erreur_buzz_jeu_01', 0.6)
        yield 44
        F.info('Metallix', F.texte(21), style='alerte', pos='haut', slot=1, dur=74); kit.sfx(D, 'tech/bips/erreur_buzz_jeu_02', 0.6)
        yield 40
        M.pose('menace_main')
        yield 40
        # ================================================================ #23 : de face sur Evan, la caméra recule au rythme des pas
        D.mark('i23'); f23 = D.f; st['m24'] = f23 + 81

        def zrecul(f):
            q = (f - f23) / PAS
            return 5.6 * (3.5 / 5.6) ** min(1.0, (int(q) + min(1.0, (q - int(q)) * 3.0)) / 24.0)
        suivi(zrecul, sx=0.74)
        # ================================================================ #24–27 : les impacts surgissent du vide
        pts = [(-9, 45), (-7, 28), (4, 36), (-10, 18), (6, 48), (-4, 10), (8, 24), (-8, 38)]
        temps = [0, 2, 4, 5, 6, 7] + [8 + 0.5 * i for i in range(18)]
        for k, b in enumerate(temps):
            yield from jq(tb(b))
            ox, oy = pts[k % len(pts)]
            fort = 1.0 if k < 2 else 0.6 + 0.02 * k
            C.effet('choc', M.x + ox, oy, fort, 'white'); C.effet('etincelles', M.x + ox, oy, 0.5, 'gold', 180.0 if ox < 0 else 0.0)
            C.son('metal3' if k < 2 else ('metal2' if k % 2 else 'metal1'), 0.9 if k < 2 else 0.7, at=M)
            kit.impact(D, E, M, 3 if k < 2 else 2, 'impact surgi du vide')
            M.pose('touche' if k % 2 == 0 else 'touche_lourd'); M.jit = 1.6; M.flash(2, 0.8); M.x += 3.0
            D.cam.shake(6 if k < 2 else 3, 5)
            if k == 8: kit.maintenant(D, F.L(27, pos='bas'))
            if k >= 8 and k % 4 == 0:
                C.effet('eclair', M.x, 30, 0.6, 'gold', 40.0 * k); C.son('craque', 0.5, at=M); decor2.degat(D, M.x, 'fissure', 26.0)
        # ================================================================ #28 : REPLAY au ralenti — ce qu'Evan a fait pendant le passage
        yield from jq(tb(17))
        walk['on'] = False; walk['trk'] = None
        sauve = (walk['x'], M.x)
        g0 = D.post.get('grade')
        if g0: D.post['grade'] = dict(g0, sat=0.45)
        xr = st['xr']
        E.warp(xr, 0.0); E.face = 1; E.play(MARCHE, fps=1.2, loop='loop')
        M.warp(xr + 205, 5.0); M.face = -1; M.pose('dash'); C.regle(M, touche=('dash', 0))
        kit._coupe(D, 'large', 'replay', xr + 110, 62.0, 5.2, 30.0, None, False, 1.0)
        F.info('Analyse de Metallix', 'Relecture au ralenti', style='info', pos='hg', dur=max(30, tb(40) - D.f - 4))
        rp = dict(on=True, v=0.72)

        def glisse():
            while rp['on']:
                M.x -= rp['v']; D.cam.cx = M.x - 40
                yield 1
        kit.maintenant(D, glisse())
        seq = [('coup_de_poing', 'bas'), ('coup_de_pied_haut', 'bas'), ('crochet_trainee', 'haut'), ('coup_de_poing_2', 'bas'),
               ('coup_en_pique', 'dessus'), ('coup_de_pied', 'bas'), ('coup_de_poing_fort', 'bas'), ('uppercut_pied_montant', 'bas'),
               ('coup_de_poing_2', 'haut'), ('coup_de_pied_haut', 'bas'), ('crochet_trainee', 'bas'), ('coup_en_pique', 'dessus'),
               ('coup_de_poing', 'bas'), ('coup_de_pied', 'haut'), ('coup_de_poing_fort', 'bas'), ('coup_de_pied_haut', 'bas'),
               ('crochet_trainee', 'haut'), ('coup_de_poing_2', 'bas'), ('coup_de_poing_fort', 'bas')]
        for k, (mv, mode) in enumerate(seq):
            yield from jq(tb(18 + k) - pre_de(mv, 1.5))
            C.effet('lueur', E.x, E.y + 16, 0.5, 'blue')
            if mode == 'bas': E.warp(M.x - 44, 0.0)
            elif mode == 'haut': E.warp(M.x - 40, 20.0)
            else: E.warp(M.x - 6, 56.0)
            yield from C.frappe(E, M, mv, pw=3 if k % 3 == 2 else 2, reaction='aucune', vite=1.5, recup=2)
        yield from jq(tb(38))
        C.effet('lueur', E.x, E.y + 16, 0.5, 'blue')
        E.warp(xr, 0.0); E.face = 1; E.air = False; E.play(MARCHE, fps=1.2, loop='loop')
        yield from jq(tb(39))
        rp['v'] = 14.0                                                    # … et Metallix le « traverse »
        yield from jq(tb(40))
        rp['on'] = False
        if g0: D.post['grade'] = g0
        C.regle(M, touche='touche')
        walk['x'] = sauve[0]; M.warp(sauve[1], 0.0); M.face = -1; M.pose('a_genoux'); marche_on()
        # ================================================================ #29–30 : analyse impossible, le noyau se fissure
        gp(M, taille=0.85)
        D.flash(3, alpha=0.5); C.son('metal4', 0.9, at=M)
        F.carte(29, style='alerte', pos='haut', dur=int(8 * PAS) - 6, son='tech/bips/erreur_buzz_jeu_03')
        for k in range(int(4 * PAS)):
            if k % 6 == 0: M.jit = 1.2; C.effet('etincelles', M.x - 4, 26, 0.4, 'gold', 60.0 * k)
            yield 1
        yield from jq(tb(44))
        D.flash(3, alpha=0.6); M.play('a_genoux_tremble', fps=12, loop='loop')
        for a_ in (20.0, 140.0, 260.0): C.effet('eclair', M.x - 3, 28, 1.0, 'gold', a_)
        C.son('craque', 0.9, at=M); C.son('eclair', 0.7, at=M); decor2.lumiere(D, M.x, 28, COUL['gold'], 1.0, 220.0, 50)
        for k in range(int(4 * PAS) - 2):
            if k % 5 == 0: M.jit = 1.6; M.flash(2, 0.6); C.effet('etincelles', M.x - 4, 28, 0.5, 'gold', 75.0 * k)
            yield 1
        # ================================================================ #31–32 : l'explosion dorée derrière lui ; ses pas ne changent pas
        yield from jq(tb(48))
        suivi(3.5, sx=0.80)
        C.stop(au); M.visible = False
        C.explosion(M.x, 26, 2.0, 'gold'); D.flash(6, alpha=0.85); D.cam.shake(18, 30)
        C.effet('debris', M.x, 10, 1.6); C.effet('onde', M.x, 26, 2.4, 'gold'); C.son('explosion3', 1.0, at=M)
        decor2.degat(D, M.x, 'cratere', 70.0); decor2.lumiere(D, M.x, 40, COUL['gold'], 1.4, 600.0, 70)
        kit.impact(D, E, M, 5, 'explosion de Super Metallix')
        yield from jq(tb(51))
        suivi(30.0, sx=0.5, sy=0.62, y=4.0, label='chaussures')            # ses chaussures, au même rythme
        yield from jq(tb(54))
        suivi(13.0, sx=0.42, sy=0.16, y=31.0)                             # il ne se retourne pas
        # ================================================================ #33 : silence complet (la musique se coupe net)
        yield from jq(tb(56))
        D.mark('i33'); walk['vol'] = 0.42
        for nom, p in (('Darky', 'bras_ballants'), ('Ashura', 'surprise'), ('Luna', 'surprise_de_face'), ('Hanane', 'leve_la_tete')):
            SP[nom].pose(p)
        walk['trk'] = None; kit.plan_groupe(D, *SP.values())
        yield 66
        gp(SP['Darky']); yield from F.L(34, pose='bras_ballants')
        yield from F.L(35, pose='surprise_main_tendue')
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.25, dur=max(4.0, D.N / 30.0 - D.f / 30.0), fi=1.5, fo=1.0)
        gp(SP['Erzo']); yield from F.L(36, pose='explique_bras_ouverts', pos='cri')
        gp(SP['Ashura']); SP['Ashura'].pose('surprise')                  # #37 : bouche bée
        yield 34
        yield from F.L(38, pose='surprise')
        # ================================================================ #39–42 : Evan s'arrête devant Chronox
        suivi(4.8, sx=0.40)
        yield 56
        walk['on'] = False; D.kit['x39'] = walk['x']; E.pose('tete_baissee')
        yield 16
        gp(E); yield from F.L(40, pose='tete_baissee')
        E.pose('neutre_profil')                                           # #41 : il relève les yeux
        yield 28
        yield from F.L(42, pose='neutre_profil', apres='pret_poings')
        kit.plan_a_deux(D, E, X)
        yield 40
        D.mark('fin'); F.fin(); C.fin()
        i13, i33 = D.marks['i13'], D.marks['i33']
        kit.musique(D, MUS, debut_s=0.0, db=-2.0, fondu_in=0.6, fondu_out=0.1,
                    cles=[(0, -9), (i13 - 12, -9), (i13 + 10, -3), (i33 - 3, -2), (i33 + 1, -80), (D.N - 1, -80)])
        yield D.N

    D.run(main())
    return D


def build_juste():
    """deux passes : la 1re mesure le début de #23 (à caler sur 42,2 s de musique), l'arrivée d'Evan et la durée"""
    D = build()
    i23, fin, x39 = D.marks.get('i23'), D.marks.get('fin'), D.kit.get('x39')
    if None in (i23, fin, x39):
        kit.avertir(D, 's22 : première passe incomplète'); return D
    lead = I23 - i23
    print(f'   ------ seconde passe : #23 à l\'image {i23}, décalage {lead} images ------')
    return build((fin + lead + 22) / 30.0, lead=lead, xc=x39 + lead * V + 66.0)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 16))
