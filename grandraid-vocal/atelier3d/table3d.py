"""Mode cozy : les persos assis autour d'une table, du buste à la tête. Les mains sont posées (ou bougent) dans le repère du siège : elles ne glissent pas quand le buste bouge.
table3d.py CLE VUE DOSSIER part/parts            VUE = face (au fond de la table) | cote (à gauche, tourné vers les autres ; l'appli le retourne pour la droite)
   écrit SCENE_III.png (ce qui dépasse de la table), SCENE_III_b1..b4 / _y1..y2_X_Y.png (bouches et clignements), dessous.png (buste caché par la table), fiche.json
table3d.py CLE VUE planche SORTIE.png COLONNES scene:debut:fin:pas[:bouche[:yeux]] …    aperçu (PX=taille d'une unité, ECH=qualité)
Scène « tour » : une image par angle de tête, tous les PAS_TETE degrés ; les autres partent de sa pose du milieu et y reviennent."""
import sys, os, math, json, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import joue3d, joue_os, persos_os, anim3d
from anim3d import MAINS, IPS, unit
from osseux import mat, ap
rd = math.radians; PLONGEE = 15.; PAS_TETE = 3
MAINS.update(autour=((.52, .50, .48, .50, .62), (0, 0, 0, 0, 0)), posee=((.84, .82, .80, .80, .50), (-4, -1, 1, 4, 0)))
# tournure du corps, angles de la tête par rapport au corps
VUES = dict(face=(.10, -60, 60), cote=(.64, -42, 39))
# hauteur de la table, bord, épaisseur de la main posée, portée, vivacité des gestes, échelle à l'écran
P_ = dict(evan=dict(zt=-1.06, r=.17, paume=(.34, .24), bouche=(-.02, -.90, -.60), tas=1.40, b=1., vif=1.08, ech=1., tasse='#2f6bff'), ink=dict(zt=-1.33, r=.11, paume=(.24, .16), bouche=(0, -.74, -.84), tas=.96, b=.84, vif=.86, ech=1., tasse='#18c4d8'), luna=dict(zt=-1.38, r=.11, paume=(.24, .17), bouche=(0, -.72, -.92), tas=1.0, b=.86, vif=.94, ech=1., tasse='#8b3fd1'), erzo=dict(zt=-.92, r=.21, paume=(.40, .27), bouche=(-.10, -1.06, -.32), tas=1.4, b=1.34, vif=1., ech=.92, tasse='#e0392b'))

def gestes(cle, vue):
    Q = P_[cle]; base = joue_os.JeuOs and (anim3d.Anim if cle == 'evan' else persos_os.PERSOS[cle].Anim); b_, r, zt, vif = Q['b'], Q['r'], Q['zt'], Q['vif']
    class AnimTable(base):
        CAN = {**base.CAN, **{c + k: v for k in 'DG' for c, v in dict(t=(3, .05, 13.5, .74), h=(3, .09, 12.5, .58), q=(3, .05, 13, .85), k=(3, .03, 11, .9)).items()}}
        def m(s, k, x, y, z, H, P, main=None, coude=(.80, .30, -.55), ep=0.):
            """Main k : poignet à x vers l'extérieur, y devant (négatif), z au-dessus du plateau ; doigts vers H, paume vers P."""
            f = np.array((1 if k == 'D' else -1, 1, 1)); o = {'t' + k: np.array((x * b_, y * b_, zt + r + z * b_)) * f, 'h' + k: unit(np.array(H) * f), 'q' + k: unit(np.array(P) * f), 'k' + k: np.array(coude) * f, 'ep' + k: ep}
            if main: o['o' + k], o['e' + k] = (np.array(v, float) for v in MAINS[main])
            return o
        def prend(s, x, y, z, H, P, coude=(.80, .30, -.55), ep=0.):
            """Main D autour de la tasse dont le milieu est à (x, y, z) dans le repère du siège."""
            H, P = unit(np.array(H, float)), unit(np.array(P, float)); W = np.array((x, y, z)) - Q['paume'][0] * H - Q['paume'][1] * P; return {'tD': W, 'hD': H, 'qD': P, 'kD': np.array(coude, float), 'epD': ep, 'oD': np.array(MAINS['autour'][0], float), 'eD': np.array(MAINS['autour'][1], float)}
        def tour(s, a):
            """Tête tournée de a degrés : le buste suit un peu, les yeux partent devant."""
            return {'tete': (a * .92 + 8, 1.5 + 4. * (1 - math.cos(rd(a))) * 2 - 7., a * .055), 'tor': -a * .30, 'pen': a * .030, 'bas': (.0009 * a, 0, 0), 'reg': (a / 60 * 1.7, .25), 'to': (0, -.012 * abs(a) / 60, 0)}
        def construit(s):
            m, g, S = s.m, (lambda nom, T, cles, **k: (S.__setitem__(nom, s.suite(T, [(t, d, p) for t, d, p in cles], graine=len(S) + 7, vif=vif, **k)), s.gestes.append(nom))), s.S
            PLAT = dict(P=(.05, .06, -1.)); OUV = dict(P=(-.35, -.30, .88), main='ouverte'); SOUP = dict(P=(-.40, -.20, .88), main='molle'); PO = dict(P=(-.35, .05, -.94), main='poing')
            # pose calme : avant-bras sur la table, une main devant l'autre
            C = {'evan': {**m('D', .40, -.94, 0, H=(-.90, -.42, -.02), main='posee', **PLAT), **m('G', .36, -.66, .02, H=(-.95, -.30, -.02), main='molle', **PLAT)}, 'ink': {**m('D', .30, -.92, 0, H=(-.92, -.38, 0), main='posee', **PLAT), **m('G', .34, -.68, 0, H=(-.95, -.25, 0), main='posee', **PLAT)},
                 'luna': {**s.prend(.50, -1.02, zt + .16, H=(-.45, -.89, .05), P=(-.89, .45, .05)), **m('G', .34, -.78, 0, H=(-.90, -.44, 0), main='posee', **PLAT)}, 'erzo': {**m('D', .40, -.86, 0, H=(-.72, -.68, 0), **PO), **m('G', .44, -.80, 0, H=(-.78, -.60, 0), **PO)}}[cle]
            s.tasse0 = {'evan': (.86, -.92), 'ink': (.66, -.76), 'luna': (.50, -1.02), 'erzo': (1.04, -.92)}[cle]
            s.cal.update({k: np.broadcast_to(np.asarray(v, float), (s.CAN[k][0],)).astype(float).copy() for k, v in {**s.tour(0), **C, 'av': 5., 'resp': 0., 'src': .35}.items()}); c = s.cal; n0 = s.tour(0)['tete']
            def t(y, x=0, rr=0): return (n0[0] + y, n0[1] + x, n0[2] + rr)                      # tête par rapport à la pose calme
            _, a0, a1 = VUES[vue]; A = list(range(a0, a1 + 1, PAS_TETE)); F = [s.pose(c, s.tour(a)) for a in A]; S['tour'] = {k: np.stack([f[k] for f in F]) for k in s.CAN}; s.boucles.add('tour'); s.angles = A
            se = 1 if vue == 'cote' else 0                                                          # de côté, les autres sont devant lui ; de face, de part et d'autre
            # --- il parle : une main se lève à peine, puis l'autre ; il cherche les regards
            g('parle1', 3.1, [(.46, .40, {**m('D', .52, -.92, .20, H=(-.10, -.95, .20), **SOUP), 'tete': t(9, -2, 2), 'src': .3, 'av': 6.5, 'tor': -4}), (.86, .28, {**m('D', .60, -.98, .38, H=(.25, -.90, .30), **OUV), 'tete': t(13, -4, 3), 'src': .6}), (1.16, .24, {**m('D', .56, -.98, .24, H=(.18, -.96, .08), **SOUP), 'tete': t(11, 4, 1), 'src': .2, 'gen': .1}),
                (1.62, .34, {**m('D', .64, -.96, .36, H=(.35, -.85, .32), **OUV), 'tete': t(-7, -1, -3), 'reg': (-.9, .1), 'tor': 2, 'src': .5}), (2.02, .30, {**m('D', .54, -.94, .18, H=(.05, -.98, .0), **SOUP), 'tete': t(-3, 3, -1), 'src': .2})])
            g('parle2', 2.9, [(.44, .38, {**m('G', .50, -.80, .20, H=(-.10, -.95, .15), **SOUP), 'tete': t(-9, 0, -3), 'reg': (-.8, 0), 'src': .3, 'tor': 4, 'pen': -1}), (.84, .28, {**m('G', .62, -.88, .36, H=(.30, -.88, .30), **OUV), 'tete': t(-12, -4, -4), 'src': .6}), (1.14, .22, {**m('G', .58, -.90, .24, H=(.20, -.96, .05), **SOUP), 'tete': t(-9, 3, -2), 'src': .2}),
                (1.56, .34, {**m('G', .46, -.80, .06, H=(-.45, -.88, 0), **PLAT, main='posee'), 'tete': t(5, -1, 2), 'reg': (.5, 0), 'tor': 0, 'src': .4}), (1.96, .28, {'tete': t(3, 2, 1), 'src': .15})])
            # il insiste : les deux mains, puis un doigt qui tapote la table
            g('parle3', 3.2, [(.48, .42, {**m('D', .58, -.92, .30, H=(.20, -.90, .30), **OUV), **m('G', .58, -.84, .30, H=(.20, -.90, .30), **OUV), 'tete': t(4, -4, 4), 'av': 3, 'src': .8, 'epD': .2, 'epG': .2}), (.86, .28, {**m('D', .54, -.96, .14, H=(.12, -.98, 0), **SOUP), **m('G', .54, -.86, .14, H=(.12, -.98, 0), **SOUP), 'tete': t(2, 4, 2), 'av': 8, 'src': .3, 'epD': 0, 'epG': 0}),
                (1.34, .34, {**m('D', .46, -.96, .26, H=(-.25, -.90, -.30), P=(-.30, .30, -.90), main='pointe'), **m('G', .40, -.68, .02, H=(-.92, -.38, 0), **PLAT, main='molle'), 'tete': t(10, -2, 3), 'src': -.1}), (1.52, .14, {**m('D', .46, -.97, .10, H=(-.25, -.88, -.42), P=(-.30, .40, -.86), main='pointe'), 'tete': t(9, 3, 2)}), (1.70, .16, {**m('D', .46, -.96, .24, H=(-.25, -.90, -.30), P=(-.30, .30, -.90), main='pointe'), 'tete': t(9, -1, 3)}), (1.86, .13, {**m('D', .46, -.97, .10, H=(-.25, -.88, -.42), P=(-.30, .40, -.86), main='pointe'), 'tete': t(7, 4, 1), 'src': .1}), (2.22, .30, {**m('D', .44, -.95, .12, H=(-.45, -.88, 0), **PLAT, main='molle'), 'tete': t(2, -1, 1), 'src': .4})])
            # --- il écoute : un petit oui de la tête
            g('opine', 1.25, [(.26, .22, {'tete': t(1, 7, 1), 'src': .15}), (.46, .18, {'tete': t(1, -1, 1), 'src': .35}), (.66, .18, {'tete': t(2, 5, 0)}), (.86, .2, {'tete': t(0, -1, 0), 'src': .1})])
            # --- la joue dans la main, il écoute tranquillement
            jo = {'evan': (.84, -.36, .12), 'ink': (.80, -.40, .30), 'luna': (.80, -.40, .26), 'erzo': (.80, -.34, .04)}[cle]; AC = {**m('G', *jo, H=(-.10, .10, .98), P=(-.92, .25, .25), main='poing' if cle in ('evan', 'erzo') else 'molle', coude=(.55, -.55, -.75)), 'pen': -5., 'av': 9., 'tor': 3., 'bas': (-.05, -.04, -.03)}
            g('accoude', 2.1, [(.72, .64, {**AC, 'tete': t(-5, 5, -11), 'src': .2, 'reg': (.8, .2)}), (1.3, .5, {'tete': t(-4, 4, -10)})]); s.pause = {'accoude': 33}
            # --- il boit un coup (la tasse suit la main) ; Ink la fait venir toute seule
            if cle == 'ink': g('boit', 3.6, [(.40, .34, {**m('D', .50, -.86, .22, H=(-.25, -.93, .20), P=(-.30, -.40, .86), main='coupe'), 'tete': t(6, 2, 1)}), (1.20, .50, {'tete': t(2, -7, 0), 'pau': .5, 'av': 3}), (1.9, .4, {'tete': t(1, -9, 0), 'pau': 1.}), (2.5, .4, {'tete': t(3, 1, 1), 'pau': .1, 'src': .3, 'av': 5})])
            else:
                X, Y = s.tasse0; Z = zt + .16 * Q['tas']; PR = dict(H=(-.35, -.93, .05), P=(-.93, -.30, .05)); pris = s.prend(X, Y, Z, **PR); bx, by, bz = Q['bouche']
                g('boit', 3.4, [(.46, .38, {**pris, 'tete': t(9, 5, 2), 'reg': (1., -.5)}), (.60, .10, pris), (1.22, .52, {**s.prend(bx + .04, by - .10, bz - .10, H=(-.45, -.88, .12), P=(-.90, -.42, 0), coude=(.95, .1, -.45), ep=.2), 'tete': t(0, -3, 0), 'reg': (0, 0), 'av': 2}), (1.62, .30, {**s.prend(bx, by, bz, H=(-.42, -.72, .55), P=(-.90, -.42, .05), coude=(.95, .1, -.40), ep=.3), 'tete': t(0, -11, 0), 'av': 0, **({'pau': 1.} if 'pau' in s.CAN else {})}), (1.95, .25, {'tete': t(0, -10, 0)}),
                    (2.62, .52, {**pris, 'tete': t(6, 4, 1), 'av': 5, 'reg': (.6, -.3), **({'pau': 0.} if 'pau' in s.CAN else {})}), (2.78, .12, pris)]); s.prise = (.60, 2.78)
            # --- il crie : le poing part en l'air et s'abat sur la table, encore et encore
            HAUT = {**m('D', .92, -.34, 1.05, H=(-.10, -.30, .95), P=(-.80, -.55, -.15), main='poing', coude=(.95, .35, -.2), ep=.6), **m('G', .56, -.72, 0, H=(-.35, -.93, 0), **PLAT, main='posee'), 'av': -2., 'tete': t(-3, -7, 2), 'src': -.5, 'bas': (0, .03, .03), 'her': .7, 'pup': .85, 'tor': 4}
            BAS = {**m('D', .50, -.92, -.02, H=(-.40, -.91, -.05), P=(-.92, .02, -.38), main='poing', coude=(.95, .3, -.3)), **m('G', .58, -.74, .0, H=(-.35, -.93, 0), **PLAT, main='posee'), 'av': 13., 'tete': t(2, 3, -2), 'src': -1., 'bas': (0, -.05, -.05), 'her': 1., 'pup': .80, 'tor': -5, 'pente': .7}
            if 'pente' not in s.CAN: BAS.pop('pente')
            bas = s.pose(c, BAS); S['crie_debut'] = s.suite(.40, [(.17, .15, HAUT), (.31, .11, BAS)], fin=False, souffle=0, vie=0, vif=2.1, arrive=bas, graine=35)
            S['crie'] = s.suite(.84, [(.34, .28, HAUT), (.50, .05, HAUT), (.62, .10, BAS)], depart=bas, fin=False, souffle=0, vie=0, vif=1.9, arrive=bas, graine=36); S['crie_fin'] = s.suite(.9, [(.25, .2, {**m('D', .44, -.92, .03, H=(-.60, -.80, 0), **PO), 'av': 6, 'tete': t(2, 5, 1), 'src': .1, 'her': .2, 'pup': 1.})], depart=bas, souffle=0, vie=.3, graine=37); s.boucles.add('crie')
            s.coups = {'crie_debut': s.choc(S['crie_debut']), 'crie': s.choc(S['crie'])}
        def choc(s, R):
            """Image où le poing touche la table."""
            z = R['tD'][:, 2]; h = z.argmax(); return int(h + np.nonzero(z[h:] < zt + r + .05)[0][0]) if (z[h:] < zt + r + .05).any() else len(z) - 1
        def pose_mains(s, j):
            """Calcule les bras pour que les mains soient exactement où on les veut, quoi que fasse le buste."""
            os_ = cle != 'evan'; V = mat(joue_os.rot('z', (joue_os if os_ else joue3d).VUE)); s.M = {}
            for nom, R in s.S.items():
                n = len(R['pen']); X = {c + k: np.zeros((n, 3)) for c in 'UFHP' for k in 'DG'}
                for i in range(n):
                    p = {c: v[i] for c, v in R.items()}
                    for k in 'DG':
                        b = s.b[k]
                        if os_:
                            if k == 'D': D = j.corps(p, souple=False)
                            T_ = D[j.c.pere[j.c.i['UpperArm_' + dict(D='L', G='R')[k]]]]; Sh = b['S'] + np.array((0, 0, .085 * p['ep' + k][0] * j.K.taille))
                        else: T_ = j.mats(p)[2]; Sh = b['S'] + np.array((0, 0, .075)) * p['ep' + k][0]
                        iv = np.linalg.inv(T_) @ V; W = ap(iv, np.array(p['t' + k])[None])[0]; w3 = iv[:3, :3]; d = W - Sh; D_ = np.linalg.norm(d); l1, l2 = b['l1'], b['l2']; u = d / D_; D_ = min(D_, (l1 + l2) * .992); W = Sh + u * D_; a = (l1 * l1 - l2 * l2 + D_ * D_) / (2 * D_); h = math.sqrt(max(l1 * l1 - a * a, 1e-6)); co = w3 @ p['k' + k]; co = unit(co - (co @ u) * u); E_ = Sh + u * a + co * h
                        X['U' + k][i], X['F' + k][i], X['H' + k][i], X['P' + k][i] = unit(E_ - Sh), unit(W - E_), unit(w3 @ p['h' + k]), unit(w3 @ p['q' + k])
                R.update(X)
    return AnimTable

class Table:
    def __init__(s, cle, vue, px=132, ech=8, l=500, h=396):
        import rend, bpy, objets as O; from mathutils import Matrix; s.bpy, s.O, s.cle, s.vue, s.px, s.l, s.h = bpy, O, cle, vue, px, l, h; Q = s.Q = P_[cle]; an = gestes(cle, vue); joue3d.VUE = joue_os.VUE = VUES[vue][0]; k = px / 132; s.l, s.h = l, h = int(l * k), int(h * k)
        s.j = joue3d.Jeu(cle, an) if cle == 'evan' else joue_os.JeuOs(cle, an); s.a = s.j.a; s.S = s.j.S; s.zt = Q['zt']; ei, pl = os.environ.get('ECH'), s
        import matieres_os, scene3d; s.st = st = rend.Studio(l, h, int(ei or ech)); s.o, s.me = scene3d.maillage(s.j.c, cle) if cle == 'evan' else matieres_os.maillage(s.j.c); sc = st.sc; cam = sc.camera; cam.data.type = 'ORTHO'; s.px1 = px * Q['ech']; cam.data.ortho_scale = max(l, h) / s.px1; e = rd(PLONGEE)
        # le point du siège, au niveau du plateau, tombe toujours au même endroit de l'image
        s.ancre = (l * (.5 if vue == 'face' else .40), h - 62 * k); dx = (l / 2 - s.ancre[0]) / s.px1; dy = (h / 2 - 62 * k) / s.px1; cible = np.array((dx, 0, s.zt)) + dy * np.array((0, math.sin(e), math.cos(e))); cam.location = cible + 20 * np.array((0, -math.cos(e), math.sin(e))); cam.rotation_euler = (math.pi / 2 - e, 0, 0)
        # lumière chaude : lampe au-dessus, bougie sur la table
        C = dict(eclat=('#fff1dd', 50), cle=('#ffe3bd', 640), debouche=('#ffc890', 120), liseG=('#ffb46a', 520), liseD=('#9fb4ff', 430)); [setattr(bpy.data.lights[n], 'color', rend.lin(c)[:3]) or setattr(bpy.data.lights[n], 'energy', w) for n, (c, w) in C.items()]
        ra = next(n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'); ra.color_ramp.elements[0].color = rend.lin('#4a3a4a'); ra.color_ramp.elements[1].color = rend.lin('#ffe8cf'); L = O.lampe('bougie', '#ffad5a', .35); L.location = (.5, -2.2, s.zt + .7); L.data.energy = 22
        # le plateau : invisible, mais il cache ce qui est dessous et renvoie un peu de lumière
        me = bpy.data.meshes.new('plateau'); me.from_pydata([(-9, -9, s.zt), (9, -9, s.zt), (9, 9, s.zt), (-9, 9, s.zt)], [], [(0, 1, 2, 3)]); me.materials.append(O.plastique('#8a5a36', .6, 0.)); s.plateau = O.obj(me); s.plateau.is_holdout = True
        s.queue = s.j.c.poids(*[n for n in s.j.c.os if n.startswith('Tail')]) > .3 if cle != 'evan' else None      # sous la table
        s.tasse = O.obj(s.fais_tasse()); s.tasse_ech = Q['tas']; s.halo = O.halo('tk', '#22d8ff', .5) if cle == 'ink' else None; s.trait = O.obj(O.coque(s.tasse.data, .022, O.contour('trait', '#35f0ff', 1.4))) if cle == 'ink' else None; s.V = mat(joue_os.rot('z', VUES[vue][0]))
        if s.trait: s.trait.visible_shadow = s.trait.visible_diffuse = s.trait.visible_glossy = False
        x, y = s.a.tasse0; s.m0 = s.V @ mat(t=(x, y, s.zt + .16 * s.tasse_ech)) @ mat(joue_os.rot('z', rd(-25)))
    def fais_tasse(s):
        O = s.O; a = np.linspace(-math.pi * .5, math.pi * .5, 16); c = s.Q['tasse']; p = [(0, -.16), (.11, -.16), (.135, -.145), (.15, 0), (.155, .15), (.15, .165), (.138, .155), (.13, .05), (.0, .05)]; em = O.plastique(c, .22, .6); return O.piece('tasse', [(O.tour(p), None, em), (O.tube(np.stack([.14 + .095 * np.cos(a), 0 * a, .095 * np.sin(a)], 1), .024), None, em), (O.tour([(0, .095), (.136, .095)]), None, O.plastique('#4a2413', .2, .6)), (O.tour([(.1485, -.05), (.1575, -.045), (.1605, .035), (.1535, .04)]), None, O.plastique('#fff6e6', .3, .4))])
    def main(s, p):
        """Repère de la main droite du perso (côté de la tasse)."""
        j = s.j; b = s.a.b['D']
        if s.cle == 'evan': M = j.mats(p)[2]; _, _, w, _, H, P = j.bras('D', p); return M @ mat(joue3d.base(H, P), w)
        D = j.corps(p); M = D[j.c.i['Hand_L']] @ mat(t=j.c.o('Hand_L')); return M
    def pose_tasse(s, nom, i):
        R = s.S[nom]; f = 0.
        if nom == 'boit' and s.cle == 'ink':
            t = i / IPS; l = joue3d.liss; f = float(l(.25, .6, t) * (1 - l(2.9, 3.3, t))); h = float(l(.45, 1.35, t) * (1 - l(2.15, 2.95, t))); w = float(l(1.3, 1.7, t) * (1 - l(1.9, 2.3, t))); p = {k: v[i] for k, v in R.items()}; D = s.j.corps(p); q = ap(D[s.j.c.i['Head']], np.array([(.05, -.66, -.84)]))[0]; A = s.m0[:3, 3]; P = A * (1 - h) + (q + (0, -.10 - .06 * (1 - w), -.06)) * h + np.array((0, 0, .10 * f * math.sin(math.pi * h) + .05 * f)); return mat(s.V[:3, :3] @ joue_os.rot('x', rd(38 * w)) @ joue_os.rot('z', rd(-25 + 40 * h)), P), f
        if nom != 'boit': return s.m0, f
        a, b = (int(round(q * IPS / 1)) for q in s.a.prise)
        if i <= a or i >= b: return s.m0, f
        p = lambda k: {c: v[k] for c, v in R.items()}; M = s.main(p(i)) @ np.linalg.inv(s.main(p(a))) @ s.m0; w = np.clip((i - (b - 6)) / 6, 0, 1)
        if w > 0: M = M.copy(); M[:3, 3] = M[:3, 3] * (1 - w) + s.m0[:3, 3] * w
        return M, f
    def rend(s, nom, i, y, bo, f):
        j = s.j; W, p, *_ = j.image(nom, i, y, bo)
        if s.queue is not None: W[s.queue] = (0, 0, s.zt - 1.)
        s.me.vertices.foreach_set('co', W.astype(np.float32).ravel()); s.me.uv_layers[0].data.foreach_set('uv', s.uv(p).astype(np.float32).ravel()); s.me.update(); M, x = s.pose_tasse(nom, i); O = s.O; M = M @ np.diag([s.tasse_ech] * 3 + [1]); O.met(s.tasse, M)
        if s.trait: O.met(s.trait, M, x > .02); O.met(s.halo, O.T(M[0, 3], M[1, 3] + .4, M[2, 3], e=.60), x > .02); O.halo_force(s.halo, .5 * x)
        s.st.image(f)
    def uv(s, p):
        if s.cle != 'evan': return s.j.uv(p)
        j = s.j
        if not hasattr(s, 'uv0'): s.uv0 = j.c.uv.astype(np.float32).copy(); s.cote_o = np.sign(j.c.P[j.c.tri[j.uv_oeil]][..., 0].mean(1)).astype(np.float32); s.iris = np.float32([.5, -.5])
        return joue3d.Plateau.uv(s_ := type('q', (), dict(uv0=s.uv0, cote_o=s.cote_o, iris=s.iris, j=j))(), p, '')
if __name__ == '__main__':
    cle, vue, mode = sys.argv[1:4]
    if mode == 'planche':
        import cv2; sortie, col, part = sys.argv[4], int(sys.argv[5]), os.environ.get('PART', '0/1'); a, b = map(int, part.split('/')); t = Table(cle, vue, int(os.environ.get('PX', 70)), 3); L = []
        for x in sys.argv[6:]: q = x.split(':'); lo, hi, pas, bo, yy = (list(map(int, q[1:])) + [0, 999, 4, 0, 0][len(q) - 1:])[:5]; L += [(q[0], i, bo, yy) for i in range(lo, min(hi, len(t.S[q[0]]['pen'])), pas)]
        for k, (n, i, bo, yy) in list(enumerate(L))[a::b]:
            f = f'{sortie}.{k:03}.png'; t.rend(n, i, yy, bo, f); q = cv2.imread(f, -1).astype(np.float32); al = q[..., 3:] / 255; fo = np.zeros_like(q[..., :3]); fo[:] = (78, 62, 70); Y = np.arange(q.shape[0])[:, None]; yb = t.ancre[1] + .46 * P_[cle]['b'] * math.sin(rd(PLONGEE)) * t.px1; fo[int(yb):] = (50, 84, 128); q = (q[..., :3] * al + fo * (1 - al)).astype(np.uint8).copy(); cv2.putText(q, f'{n} {i}', (4, 13), 0, .42, (255, 255, 255), 1, 16); cv2.imwrite(f, q)
        sys.exit()
    import cv2, morceaux; dos, part = sys.argv[3:5]; a, b = map(int, part.split('/')); os.makedirs(dos, exist_ok=True); t = Table(cle, vue); j, S = t.j, t.S; e = rd(PLONGEE)
    # boit : rien ne bouge au début ni à la fin que les mains, on garde tout ; accoude : l'appli fait une pause au milieu
    ecran = lambda W: np.stack([t.ancre[0] + W[:, 0] * t.px1, t.ancre[1] - ((W[:, 2] - t.zt) * math.cos(e) + W[:, 1] * math.sin(e)) * t.px1], 1)
    if a == 0:
        m = t.a.angles.index(0) if 0 in t.a.angles else int(np.abs(np.array(t.a.angles)).argmin()); f = f'{dos}/dessous.png'
        if not os.path.exists(f):
            t.rend('tour', m, 0, 0, f'{dos}/_d1.png'); t.plateau.is_holdout = False; t.plateau.hide_render = True; t.tasse.hide_render = True; t.rend('tour', m, 0, 0, f'{dos}/_d0.png'); t.plateau.is_holdout = True; t.plateau.hide_render = False
            d0, d1 = (cv2.imread(f'{dos}/_d{k}.png', -1) for k in (0, 1)); d0[..., 3] = (d0[..., 3] * (1 - d1[..., 3] / 255.)).round().astype(np.uint8); d0[:int(t.ancre[1] - 60)] = 0; z = cv2.erode((d0[..., 3] > 120).astype(np.uint8), np.ones((5, 5), np.uint8)); nb, lab, st, _ = cv2.connectedComponentsWithStats(z); z = cv2.GaussianBlur(cv2.dilate((lab == 1 + st[1:, 4].argmax()).astype(np.uint8) * 255, np.ones((5, 5), np.uint8)), (3, 3), 0) if nb > 1 else z * 0      # rien que le buste : ni liserés de bras, ni bouts de doigts
            d0[..., 3] = np.minimum(d0[..., 3], z); cv2.imwrite(f, d0); [os.remove(f'{dos}/_d{k}.png') for k in (0, 1)]
        json.dump(dict(cle=cle, vue=vue, ips=IPS, l=t.l, h=t.h, ancre=[round(v, 1) for v in t.ancre], unite=round(t.px1, 2), angles=t.a.angles, milieu=m, gestes=t.a.gestes, boucles=sorted(t.a.boucles), coups=t.a.coups, pause=t.a.pause, scenes={n: len(R['pen']) for n, R in S.items()},
            tete=[[round(float(v), 1) for v in ecran(np.stack([(lambda W: [W[:, 0].mean(), W[:, 1].mean(), W[:, 2].max()])(j.image('tour', i, 0, 0)[0][np.unique(j.c.tri[j.uv_oeil])])]))[0]] for i in range(len(t.a.angles))]), open(f'{dos}/fiche.json', 'w'))
    L = [(n, i) for n, R in S.items() for i in range(len(R['pen']))]; seul = os.environ.get('SEUL'); L = [x for x in L if not seul or x[0] in seul.split(',')]
    def points(n, i, y, bo): W = j.image(n, i, y, bo)[0]; return W
    morceaux.calcule(t, t.l, t.h, L[a::b], dos, a, points, ecran, ('crie_debut', 'crie', 'crie_fin', 'boit'))
