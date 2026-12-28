"""L'internat, nuit du 10 au 11 mai 2025 : accueil, couloir des chambres, grand salon, issue de secours."""
import sys; from mobilier import *
m = Monde('internat', 9, couches=('normal', 'nuit', 'alarme', 'salon'), ciel={'nuit': (('#2a3a72', .16), ('#4a4a86', .10), ('#0a0a14', .0))}, volume=(.75, .8)); P = Mobilier(m)
H, HS = 3., 3.9; VI = ('platre', '#cdbfd9'); BAS = (1.05, 'bois', '#5b4a72'); CH = [('platre', '#c9d0e2'), ('platre', '#e0cdd6'), ('platre', '#cfd8cc'), ('platre', '#ddd2c4')]
for n, a, b in (('accueil', (-20, 0, -5), (-10, H, 5)), ('couloir', (-10, 0, -1.6), (22, H, 1.6)), ('ch101', (-9.4, 0, 1.6), (-3.6, H, 7.4)), ('eau1', (-3.6, 0, 1.6), (-.4, H, 7.4)), ('ch102', (-.4, 0, 1.6), (5.4, H, 7.4)), ('ch103', (6., 0, 1.6), (12., H, 7.4)), ('eau2', (12., 0, 1.6), (15.2, H, 7.4)), ('ch104', (15.2, 0, 1.6), (21.2, H, 7.4)), ('ch105', (-9.4, 0, -7.4), (-3.6, H, -1.6)), ('laverie', (-3.6, 0, -7.4), (2.4, H, -1.6)), ('ch106', (2.4, 0, -7.4), (8.4, H, -1.6)), ('ch107', (9., 0, -7.4), (15., H, -1.6)), ('salon', (22, 0, -8), (40, HS, 8)), ('issue', (40, 0, 3.4), (49, H, 6.6))): m.zone(n, a, b)
m.zone('dehors', (49, 0, -1), (62, 9, 11), ext=True)
Z = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Z[n]; return m.zones[m.z]
# sols et plafonds
for n, mt, c, hp in (('accueil', 'carrelage', '#a99fbb', H), ('couloir', 'moquette', '#6a4a64', H), ('ch101', 'parquet', '#a08a80', H), ('ch102', 'parquet', '#9a8a94', H), ('ch103', 'parquet', '#a08a80', H), ('ch104', 'parquet', '#9a8a94', H), ('ch105', 'parquet', '#a08a80', H), ('ch106', 'parquet', '#9a8a94', H), ('ch107', 'parquet', '#a08a80', H), ('eau1', 'faience', '#c5d0de', H), ('eau2', 'faience', '#c5d0de', H), ('laverie', 'carrelage', '#b9bfd0', H), ('salon', 'parquet', '#94786f', HS), ('issue', 'lino', '#8d8aa2', H)):
    z = dans(n); a, b = z['a'], z['b']; m.sol(a[0], a[2], b[0], b[2], 0, mt, c); m.plafond(a[0], a[2], b[0], b[2], hp, 'platre' if n[:2] == 'ch' or n == 'salon' else 'dalle', '#cfc8da' if n != 'salon' else '#b9a9bd')
D = lambda x: (x - .475, x + .475, 0, 2.12); F1 = lambda c, l=1.8: (c - l / 2, c + l / 2, .95, 2.5)
# murs du couloir : portes nord et sud
PN, PS = {101: -5.2, 'eau1': -2., 102: 1., 103: 8.6, 'eau2': 13.6, 104: 17.4}, {105: -6.4, 'lav': -.6, 106: 5.4, 107: 12.}
m.z = Z['couloir']; m.mur((-10, 1.6), (22, 1.6), H, trous=[D(x + 10) for x in PN.values()], A=VI, B=('platre', '#cfcbe0'), bas=(BAS, None)); m.mur((-10, -1.6), (22, -1.6), H, trous=[D(x + 10) for x in PS.values()], A=('platre', '#cfcbe0'), B=VI, bas=(None, BAS))
[porte_mur(m, P, x, 1.6) for x in PN.values()]; [porte_mur(m, P, x, -1.6) for x in PS.values()]
# cloisons des chambres nord
for x, ouv in ((-9.4, []), (-3.6, [D(3.4)]), (-.4, [D(3.4)]), (5.4, []), (6., []), (12., [D(3.4)]), (15.2, [D(3.4)]), (21.2, [])):
    c = CH[int(abs(x)) % 4]; m.mur((x, 1.6), (x, 7.4), H, trous=ouv, A=c, B=c); [porte_mur(m, P, x, 5., 'z') for _ in ouv]
for x, ouv in ((-9.4, []), (-3.6, [D(2.2)]), (2.4, [D(2.2)]), (8.4, []), (9., []), (15., [])):
    c = CH[(int(abs(x)) + 1) % 4]; m.mur((x, -7.4), (x, -1.6), H, trous=ouv, A=c, B=c); [porte_mur(m, P, x, -5.2, 'z') for _ in ouv]
m.mur((-9.4, 7.4), (21.2, 7.4), H, trous=[F1(x + 9.4) for x in (-6.5, 2.5, 9., 18.2)], A=('platre', '#cfd0e0')); m.mur((15., -7.4), (-9.4, -7.4), H, trous=[F1(15. - x) for x in (-6.5, 5.4, 12.)], A=('platre', '#cfd0e0'))
for x, c in ((-6.5, '#4a5a8a'), (2.5, '#8a4a6a'), (9., '#3a3a4a'), (18.2, '#5a7a6a')): fenetre_mur(m, P, x, 1.725, 7.4, 180, 1.8, 1.55, c)
for x, c in ((-6.5, '#7a5a8a'), (5.4, '#8a6a4a'), (12., '#4a6a7a')): fenetre_mur(m, P, x, 1.725, -7.4, 0, 1.8, 1.55, c)
# accueil
z = dans('accueil'); m.mur((-10, 5), (-20, 5), H, trous=[F1(3.4, 2.4), F1(7., 2.4)], A=VI, bas=BAS); m.mur((-20, -5), (-10, -5), H, A=VI, B=VI, bas=(None, BAS)); m.mur((-20, 5), (-20, -5), H, trous=[(3.9, 6.1, 0, 2.3)], A=VI, bas=BAS); m.mur((-10, -5), (-10, 5), H, trous=[(3.9, 6.1, 0, 2.5)], A=VI, B=VI, bas=BAS)
[fenetre_mur(m, P, x, 1.725, 5, 180, 2.4, 1.55, '#5a3a5e', nx=3) for x in (-13.4, -17.)]
porte_mur(m, P, -20, 0, 'z', 2.2); porte_mur(m, P, -10, 0, 'z', 2.2)
P('comptoir', (-15, 0, -2.6), 0, l=3.4); P('ordinateur', (-15.7, .95, -2.7), 180, img='cameras'); P('lampe_table', (-14, .95, -2.7)); P('tabouret', (-15.6, 0, -3.5), h=.65); P('pile_livres', (-14.9, .95, -2.6)); P('cadre', (-15, 1.8, -4.9), img='plan', l=1.2, h=.88); P('etagere', (-12.4, 0, -4.7), l=1.4, h=1.9, graine=3); P('etagere', (-17.6, 0, -4.7), l=1.2, h=1.9, graine=8); P('canape', (-18.9, 0, 3.6), 135, col='#4f5a86'); P('table_basse', (-17.6, 0, 2.6), 135, l=1., prof=.6); P('distributeur', (-10.5, 0, 3.6), -90); P('plante', (-19.4, 0, -4.4), h=1.3); P('plante', (-10.6, 0, -4.3), h=1.1, graine=2); P('decalque', (-16, .006, 1.), (-90, 0, 20), l=3.2, h=2.1, img='tapis'); P('banc', (-13, 0, 4.5), 180); P('horloge', (-15, 2.5, -4.9)); P('affiche', (-10.1, 1.6, -3.4), -90, img='disparu'); P('affiche', (-19.9, 1.6, -3.), 90, img='silence', l=.55); P('extincteur', (-10.12, .7, -2.2), -90); P('poubelle', (-11, 0, -4.5)); P('enseigne', (-19.86, 2.62, 0), 90)
# couloir : vie et traces de la nuit
g = np.random.default_rng(7)
for x, z_, r, im, l in ((-8.4, 1.51, 180, 'courir', .5), (-1., -1.51, 0, 'club', .5), (3.2, 1.51, 180, 'cantine', .5), (6.4, 1.51, 180, 'dessin2', .34), (7., 1.51, 180, 'dessin0', .32), (10.6, 1.51, 180, 'bal', .52), (8.6, -1.51, 0, 'interdit', .7), (15.4, 1.51, 180, 'plan', .8), (17., -1.51, 0, 'disparu', .5), (19.4, -1.51, 0, 'maths', .5)): P('affiche', (x, 1.6, z_), r, img=im, l=l, h={'interdit': .48, 'plan': .58, 'club': .5}.get(im, 0.))
for k, (n, x) in enumerate(PN.items()): isinstance(n, int) and P('enseigne', (x + .72, 1.75, 1.49), 180, img=f'n{n}', l=.24, h=.16, lueur=.05)
for n, x in PS.items(): isinstance(n, int) and P('enseigne', (x + .72, 1.75, -1.49), 0, img=f'n{n}', l=.24, h=.16, lueur=.05)
P('banc', (-8.4, 0, -1.2), 0); P('radiateur', (3.2, 0, 1.5), 180, l=1.2); P('radiateur', (15.4, 0, 1.5), 180, l=1.2); P('plante', (6.8, 0, -1.2), h=.9, graine=4); P('table', (20.4, 0, -1.2), 0, l=1., prof=.45); P('lampe_table', (20.4, .78, -1.2)); P('extincteur', (10., .7, -1.5)); P('carton', (18.8, 0, 1.25), 20); P('carton', (19.3, 0, 1.2), -8, t=.36); P('poubelle', (14.6, 0, -1.3)); P('enseigne', (21.8, 2.72, 0), -90, double=True); P('decalque', (4.6, .006, .2), (-90, 0, 40), l=1.7, img='encre0'); P('decalque', (11.4, .006, -.6), (-90, 0, 10), l=1.4, img='encre2'); P('decalque', (4.4, 1.7, 1.512), 180, l=1.2, img='griffes'); P('decalque', (12.9, 1.9, -1.512), 0, l=1.6, img='fissure'); P('decalque', (0, 1.7, 1.512), 180, l=1.7, h=.7, img='fais_attention'); [P('pieu_encre', (x, 0, z_), g.uniform(0, 360), e=.8, h=2.2, graine=i) for i, (x, z_) in enumerate(((4.5, 1.2), (11., -1.25), (16.2, 1.3), (-3.6, -1.35)))]
# chambres
def chambre(n, col, col2, sud=0, extra=()):
    z = dans(n); x0, x1 = z['a'][0], z['b'][0]; s = -1 if sud else 1; zf, zp = (z['a'][2], z['b'][2]) if sud else (z['b'][2], z['a'][2]); cx = (x0 + x1) / 2
    P('lit_superpose', (x0 + .62, 0, zf - s * 1.15), 180 if not sud else 0, col=col, col2=col2); P('lit', (x1 - .66, 0, zf - s * 1.15), 180 if not sud else 0, col=col2, defait=1); P('table_nuit', (x1 - 1.5, 0, zf - s * .32), 180 if not sud else 0); P('lampe_table', (x1 - 1.5, .56, zf - s * .32)); P('armoire', (x0 + 1.7 if n in ('ch101', 'ch103', 'ch104') else x1 - .8, 0, zp + s * .36), 0 if not sud else 180); P('decalque', (cx, .006, (zf + zp) / 2 + s * .4), (-90, 0, 0), l=2.1, img='tapis_rond')
    m.lampe((cx, H - .12, (zf + zp) / 2), '#ffe2b8', 1.3, 'normal', r=.14); P('plafonnier', (cx, H, (zf + zp) / 2))
chambre('ch101', '#4a5a8a', '#8a4a6a'); chambre('ch102', '#c97aa6', '#7a5ac2'); chambre('ch103', '#3a3a52', '#5a3a86'); chambre('ch104', '#5a7a6a', '#c98a5a'); chambre('ch105', '#7a5a8a', '#4a6a8a', 1); chambre('ch106', '#a86a4a', '#4a5a5a', 1); chambre('ch107', '#5a6a8a', '#8a4a5a', 1)
P('bureau_eleve', (-7.2, 0, 2.2), 180); P('chaise_ecole', (-7.2, 0, 2.8), 180); P('affiche', (-9.31, 1.7, 3.4), 90, img='poing', l=.8, h=.62); P('affiche', (5.31, 1.7, 3.6), -90, img='dessin0', l=.5); P('affiche', (5.31, 1.7, 4.4), -90, img='dessin2', l=.45); P('plante', (.2, 0, 7.), h=.8, graine=9); P('piano', (4.6, 0, 2.15), 0) if False else P('commode', (3.9, 0, 1.98), 0); P('affiche', (6.09, 1.7, 3.2), 90, img='cible', l=.6, h=.6); P('caisse', (11.4, 0, 2.2), 10, t=.6); P('caisse', (10.7, 0, 2.1), -6, t=.5); P('tele_vieille', (6.6, 0, 2.3), 45); P('decalque', (17.6, 1.4, 1.71), 0, l=1.3, img='coulure', h=1.6); P('bureau_eleve', (20.4, 0, 2.3), 180); P('chaise_ecole', (20.2, 0, 3.3), 120); P('bureau_eleve', (-8.6, 0, -2.3), 90); P('etagere', (7.9, 0, -2.1), 180, l=1., h=1.8, graine=6); P('commode', (10.2, 0, -1.98), 180)
# salles d'eau, laverie
for n, x0 in (('eau1', -3.6), ('eau2', 12.)): dans(n); [(P('lavabo', (x0 + .7 + i * .9, 0, 7.3), 180), P('miroir', (x0 + .7 + i * .9, 1.5, 7.29), 180)) for i in range(3)]; P('toilette', (x0 + 2.8, 0, 2.2), -90); P('paravent', (x0 + 1.9, 0, 2.5), 90, col='#a9b2c6'); P('neon', (x0 + 1.6, H - .03, 4.6), 0); m.lampe((x0 + 1.6, H - .08, 4.6), '#e6f0ff', 1.5, 'normal', 'plaque', taille=(1.16, .12), halo=.45)
dans('laverie')
@meuble()
def machine_laver(): F = Forme(); F.boite((0, .44, 0), (.62, .88, .6), 'metal_peint', '#dfe2ec', .02); F.cyl((0, .42, .29), (0, .42, .325), .21, n=20, mat='metal', col=METAL); F.cyl((0, .42, .3), (0, .42, .33), .16, n=20, mat='plastique', col='#1c2230'); F.boite((0, .78, .305), (.5, .1, .012), 'plastique', '#9a94ac', .004); F.boule((.18, .78, .315), .028, 10, 'plastique', SOMBRE); return F
[P('machine_laver', (-2.9 + i * .68, 0, -7.), 0) for i in range(5)]; P('table', (1.1, 0, -3.6), 90, l=1.6, prof=.7); P('carton', (1.1, .78, -3.4), 12, t=.36, ouvert=1); P('banc', (-3.1, 0, -2.4), 90, l=1.) if False else None; [P('neon', (x, H - .03, -4.6), 0) for x in (-2., .9)]; [m.lampe((x, H - .08, -4.6), '#e6f0ff', 1.3, 'normal', 'plaque', taille=(1.16, .12), halo=.45) for x in (-2., .9)]
# ── le grand salon ──
z = dans('salon'); MS = ('platre', '#c4a9b8'); BS = (1.2, 'bois', '#5d3f4e'); m.mur((40, 8), (22, 8), HS, trous=[(t, t + 2.6, .7, 3.) for t in (1.6, 5.2, 8.8, 12.4)], A=MS, bas=BS); m.mur((22, -8), (40, -8), HS, A=None, B=MS, bas=(None, BS)); m.mur((22, 8), (22, -8), HS, trous=[(6.9, 9.1, 0, 2.5)], A=MS, B=None, bas=(BS, None)); m.mur((40, -8), (40, 8), HS, trous=[(11.9, 14.1, 0, 2.4)], A=MS, B=VI, bas=(BS, None)); porte_mur(m, P, 22, 0, 'z', 2.2); porte_mur(m, P, 40, 5, 'z', 2.2)
[fenetre_mur(m, P, 40 - t - 1.3, 1.85, 8, 180, 2.6, 2.3, '#6a2f3e', nx=3, ny=3) for t in (1.6, 5.2, 8.8, 12.4)]
[P('pilier', (x, 0, z_), 0, h=HS, t=.46, mat='bois', col='#6d4a5a') for x in (27.4, 34.) for z_ in (-3.6, 3.6)]; [m.fixe.boite((31, HS - .14, z_), (18, .28, .3), 'bois', '#5d3f4e', .02, bois=0, decoupe=1.) for z_ in (-3.6, 3.6)]
P('decalque', (30.6, .006, 0), (-90, 0, 0), l=5.4, h=3.6, img='tapis'); P('canape', (30.6, 0, -1.9), 0, l=2.6); P('canape', (30.6, 0, 1.9), 180, l=2.6, col='#4f5a86'); P('fauteuil', (32.9, 0, .1), -90); P('table_basse', (30.6, 0, 0), 0, l=1.6, prof=.8); P('pouf', (28.6, 0, .4), 20); P('billard', (25., 0, 4.9), 8); P('cheminee', (22.34, 0, -5.2), 90); P('fauteuil', (24.4, 0, -6.4), 60, col='#5a4a7a'); P('fauteuil', (24.6, 0, -4.2), 110, col='#5a4a7a'); P('etagere', (26.6, 0, -7.75), 0, l=1.6, h=2.6, n=6, graine=1); P('etagere', (28.3, 0, -7.75), 0, l=1.6, h=2.6, n=6, graine=2); P('piano', (31.2, 0, -7.5), 0); P('tabouret', (31.2, 0, -6.8), h=.5)
# coin cuisine
P('comptoir', (35.6, 0, -4.6), 0, l=3.6, col='#6a4a5e'); P('comptoir', (37.72, 0, -5.8), 90, l=2.2, col='#6a4a5e') if False else None; [P('tabouret', (x, 0, -3.85), h=.72) for x in (34.4, 35.4, 36.6)]; P('frigo', (39.5, 0, -7.4), -90); P('cuisiniere', (38.2, 0, -7.6)); P('comptoir', (36.6, 0, -7.6), 0, l=2.4, col='#7a8296'); P('micro_ondes', (36., .95, -7.65)); P('table_ronde', (37., 0, 1.8)); [P('chaise', (37 + math.cos(a) * .95, 0, 1.8 + math.sin(a) * .95), -90 - math.degrees(a) + g.uniform(-12, 12)) for a in (.3, 1.9, 3.6, 5.2)]; P('meuble_tele', (28.6, 0, 7.55), 180) if False else P('plante', (33.6, 0, 7.4), h=1.5, graine=5); P('plante', (22.7, 0, 2.3), h=1.4, graine=7); P('affiche', (39.9, 1.9, -1.4), -90, img='affiche_ville', l=.8); P('cadre', (39.9, 2., .6), -90, img='photo', l=1., h=.76); P('cadre', (22.12, 2.2, -5.2), 90, img='lune', l=.8, h=.8); P('horloge', (22.12, 2.95, 0), 90); P('enseigne', (39.86, 2.62, 5), -90); P('decalque', (33.2, .007, -1.2), (-90, 0, 30), l=2., img='encre1'); P('tele_vieille', (39.4, .78, -2.6), -90); P('commode', (39.6, 0, -2.6), -90, l=.9)
[P('guirlande', (31, HS - .3, z_), 0, l=6., fleche=.5, n=14) for z_ in (-3.4, 3.4)]
# issue de secours
dans('issue'); m.mur((40, 3.4), (49, 3.4), H, A=None, B=VI, bas=(None, BAS)); m.mur((49, 6.6), (40, 6.6), H, A=None, B=VI, bas=(None, BAS)); m.mur((49, 3.4), (49, 6.6), H, trous=[(.5, 2.7, 0, 2.3)], A=VI, bas=BAS); porte_mur(m, P, 49, 5, 'z', 2.2); P('enseigne', (48.86, 2.65, 5), -90, l=.7, h=.27, lueur=1.); P('extincteur', (44, .7, 3.52)); P('affiche', (45.4, 1.6, 6.49), 180, img='plan', l=.8, h=.58); P('carton', (47.8, 0, 3.8)); P('banc', (43., 0, 6.2), 180)
# parvis derrière l'issue
dans('dehors'); m.sol(49, -1, 62, 11, -.02, 'herbe', '#4a5a50'); m.sol(49, 3.8, 57, 6.2, -.005, 'dalle', '#6d6a80'); [P('sapin', (x, 0, z_), g.uniform(0, 360), h=h_, neige=0, graine=i) for i, (x, z_, h_) in enumerate(((52, .6, 5), (55.5, 9.6, 6), (58, 2, 6.5), (59.5, 6.5, 7), (52.5, 9.4, 5.5), (56, -.2, 6)))]; P('lampadaire', (53.4, 0, 7.2), 180); m.lampe((53.4, 4.1, 6.3), '#ffdca8', 3., 'nuit', r=.12, halo=.6)
[P('porte', (-20, 0, z_), r, vitre=1, l=1.1, col='#5a4c66') for z_, r in ((1.1, 90), (-1.1, -90))]
# ── lumières ──
neons(m, P, [(-17.5, 0), (-12.5, 0), (-15, 3.2)], H, 0, 1.7); neons(m, P, [(x, 0) for x in (-7.5, -3, 1.5, 6, 10.5, 15, 19.5)], H, 0, 1.55, mort=(2, 5)); neons(m, P, [(42.5, 5), (46.5, 5)], H, 0, 1.5)
m.lampe((-14, 1.35, -2.7), '#ffcf94', 1.1, 'normal', r=.08); m.lampe((20.4, 1.15, -1.2), '#ffcf94', 1., 'normal', r=.08)
# salon : suspensions chaudes et feu
for x, z_ in ((26., .2), (30.6, 0), (36.4, 1.6), (35.6, -4.4), (25., 4.8)): P('suspension', (x, HS, z_), h=1.1); m.lampe((x, HS - 1.32, z_), '#ffc98a', 1.75, 'salon', r=.12, halo=.35)
m.lampe((22.75, .5, -5.2), '#ff8a3a', 2., 'salon', r=.2, halo=.5); m.lampe((39.1, 1.1, -2.6), '#a9c4ff', .8, 'salon', r=.15)
# lune, blocs de secours
m.lampe((0, 0, 0), '#a4b8ff', 1.7, 'nuit', 'soleil', r=.012, dir=(-.35, -.62, -.78)); m.lampe((0, 0, 0), '#8ea6f0', .5, 'nuit', 'soleil', r=.02, dir=(.2, -.7, .7))
for x, y, z_ in ((-19.7, 2.5, 0), (21.6, 2.55, 0), (39.6, 2.45, 5), (48.6, 2.45, 5)): m.lampe((x, y, z_), '#3dff9a', .42, 'nuit', r=.08)
# alarme : gyrophares rouges
@meuble(None, False)
def gyrophare(): F = Forme(); F.cyl((0, 0, 0), (0, -.04, 0), .09, n=12, mat='metal_peint', col=SOMBRE); F.tour((0, -.16, 0), [(0, 0), (.05, .01), (.075, .06), (.075, .12)], 12, 'plastique', '#ff3a34'); return F
for x, y, z_ in ((-15, H, .4), (-5.4, H, 0), (4., H, 0), (13., H, 0), (44.5, H, 5)): P('gyrophare', (x, y, z_)); m.lampe((x, y - .2, z_), '#ff2a20', .62, 'alarme', r=.08, halo=.45)
for x, z_ in ((24.6, -.8), (37.4, 4.6)): P('gyrophare', (x, HS, z_)); m.lampe((x, HS - .2, z_), '#ff2a20', .95, 'alarme', r=.1, halo=.5)
# objets mobiles du chapitre
[P.cle('porte', _nom=f'porte{k}', num=str(k), col=c) for k, c in ((101, '#7a6a86'), (102, '#86607c'), (103, '#5f5a80'), (104, '#6a7a78'), (105, '#7a6a86'), (106, '#86706a'), (107, '#6a6f8a'))]
P.cle('porte_metal', _nom='porte_sortie', l=1.1, col='#6a5a78'); P.cle('porte', _nom='porte_eau', col='#7a86a0'); P.cle('porte', _nom='porte_vitree', vitre=1, l=1.1, col='#5a4c66'); P.cle('armoire', _nom='cachette', l=1., col='#77605f'); P.cle('pieu_encre', _nom='barriere', h=2.5, graine=11)
@meuble(None)
def trousseau(): F = Forme(); F.tube([(math.cos(a) * .05, .012, math.sin(a) * .05) for a in np.linspace(0, 6.28, 15)], .006, 6, 'metal', '#d8c27a', bouts=False); [(F.boite((x, .01, .1), (.018, .008, .09), 'metal', c, .002), F.boite((x + .012, .01, .13), (.02, .008, .012), 'metal', c, .002)) for x, c in ((-.03, '#d8c27a'), (.0, '#c9c5d3'), (.03, '#d8c27a'))]; return F
@meuble(None)
def flash_boite():
    F = Forme(); F.boite((0, .06, 0), (.34, .12, .24), 'metal_peint', '#4a5a4a', .01); [F.cyl((x, .1, 0), (x, .24, 0), .034, n=12, mat='metal', col='#c9ccd6') for x in (-.08, .08)]; [F.cyl((x, .24, 0), (x, .27, 0), .018, n=8, mat='metal', col='#c2303e') for x in (-.08, .08)]; return F
@meuble(None)
def lacets_paire(): F = Forme(); [F.tube([(x0 + math.cos(t) * .07, .012 + .004 * t, math.sin(t * 1.3) * .08) for t in np.linspace(0, 9, 26)], .007, 6, 'tissu', '#f1ecf4') for x0 in (-.05, .06)]; return F
@meuble(None)
def disjoncteur(): F = Forme(); F.boite((0, 0, .05), (.42, .56, .1), 'metal_peint', '#8a90a6', .012); F.boite((0, .02, .106), (.32, .42, .01), 'metal_peint', '#5a6078', .006); [F.boite((-.09 + i * .06, .08, .118), (.03, .07, .02), 'plastique', SOMBRE, .004) for i in range(4)]; F.boite((0, -.12, .12), (.06, .14, .03), 'plastique', '#c2303e', .008); return F
[P.cle(n, _nom=n) for n in ('flash_boite', 'lacets_paire', 'trousseau')]; P('disjoncteur', (39.9, 1.45, -5.4), -90)
# ── repères ──
R = m.repere; R('depart', (-13.6, 0, .4), 90); R('menu', (23.6, 0, 1.6), 100); R('accueil', (-15, 0, 0), 90); R('bout', (20.6, 0, 0), -90); R('salon', (24., 0, 0), 90); R('centre', (31, 0, 0), 0); R('issue', (46.5, 0, 5), 90); R('sortie', (48.2, 0, 5), 90); R('cuisine', (36, 0, -6.2), 0); R('cheminee', (24., 0, -5.2), 90); R('disjoncteur', (39.4, 0, -5.4), 90)
for n, x in PN.items(): R(f'p{n}', (x - .475, 0, 1.6), 0); R(f'd{n}', (x, 0, 3.2), 0)
for n, x in PS.items(): R(f'p{n}', (x - .475, 0, -1.6), 0); R(f'd{n}', (x, 0, -3.2), 180)
m.cuire(apercu='apercu' in sys.argv)
