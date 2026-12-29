"""Tous les bruits du jeu et leur recette. K : prise du recueil open-game-sfx-index (CC0) ; E : prise du recueil ESC-50 (licence de chaque auteur) ; Z : synthèse ; M : mélange de couches.
v : volume, var : variation de vitesse, echo : part de la pièce, boucle : son continu."""
import csv, json, os, re
RAC = os.environ.get('SONS_LOCAL') or '/home/user'; KI = RAC + '/legerdo/open-game-sfx-index/'; EI = RAC + '/karolpiczak/esc-50/'
_k = {}
def K(n, **o):
    if not _k: _k.update({x['file_ogg'][6:-4]: x for x in json.load(open(KI + 'index.json'))['sounds'] if x.get('file_ogg')})
    x = _k[n]; d = 'rubberduck' in n; return {'local': 'legerdo/open-game-sfx-index/' + x['file_ogg'], 'title': x['title'], 'creator': 'rubberduck' if d else 'Kenney', 'via': 'opengameart.org' if d else 'kenney.nl', 'licence': 'CC0', 'lot': x['pack'].replace('oga-rubberduck-', '').replace('-', ' '), **o}
_e = {}
def E(n, **o):
    if not _e: _e.update({m[1]: (m[2], m[3], m[4], m[5]) for m in re.finditer(r'^- \[(\d-\d+-[A-Z])\.ogg\]: clip derived from (.*?)\s*\((http\S*)\)\s*by (.*?) \[(.*?)\]', open(EI + 'LICENSE', encoding='utf8').read(), re.M)})
    t, u, a, l = _e[n]; assert l in ('CC0', 'CC-BY'), (n, l); f = [x for x in os.listdir(EI + 'audio') if x.startswith(n + '-')][0]; return {'local': 'karolpiczak/esc-50/audio/' + f, 'title': t, 'creator': a, 'licence': 'CC BY 3.0' if l == 'CC-BY' else l, 'page': u, 'via': 'freesound.org, recueil ESC-50', **o}
def Z(nom, gr=1, **a): o = {k.lstrip('_'): a.pop(k) for k in [k for k in a if k[0] == '_' or k == 'g']}; return {'synthese': nom, 'graine': gr, 'args': a, **o}
def M(*c, **o): return {'couches': list(c), **o}
I = 'impact-sounds/'; R1 = 'oga-rubberduck-100-foley/'; R2 = 'oga-rubberduck-foley-100-v2/sfx100v2_'; MB = 'oga-rubberduck-metal-wood-100/'; RP = 'rpg-audio/'; U = 'ui-audio/'; F = 'oga-footsteps/'
def bois(k, i, **o): return K(f'{I}impactWood_{k}_00{i}', **o)
def coups(src, T, G=None, **o): return [dict(src(i), t=t, g=(G[i] if G else 0), **o) for i, t in enumerate(T)]
S = {}
def s(n, *c, **d): S[n] = (list(c), d)
# ── portes, verrous, chaise
s('porte_ouvre', *[M(K(RP + 'doorOpen_%d' % i), E('5-177779-A', de=.2, a=1.3, g=-14 - 2 * i, r=.9 + .08 * i)) for i in (1, 2)], v=.6, var=.08)
s('porte_ferme', *[K(RP + 'doorClose_%d' % i, r=.94) for i in (1, 2, 3)], v=.6, var=.07)
s('porte_claque', *[M(K(R1 + 'slam_0%d' % i), Z('boum', i, l=.9, f=(120, 44), chute=.25, clac=.4, g=-5)) for i in (2, 4)], v=1, var=.05)
s('porte_grince', *[E('1-51805-H', r=.8), E('5-177779-A', r=.8), E('1-51805-H', r=.66)], v=.5, var=.1, l=2.4)
s('poignee', *[K(RP + 'metalLatch', r=q) for i, q in ((1, .9), (2, 1.05))], v=.45, var=.1)
s('poignee_bloque', *[M(*coups(lambda i: K(RP + 'metalLatch', r=.86 + .05 * i), T, [0, -3, -5]), *coups(lambda i: bois('medium', i), [x + .03 for x in T], [-7, -9, -11])) for T in ([0, .23, .4], [0, .19, .52])], v=.75, var=.06)
s('poignee_resiste', *[M(K(RP + 'metalLatch', r=.8), bois('heavy', i, g=-3, t=.05), Z('frottement', i, l=.35, f=(500, 900, 400), g=-13, _t=.02)) for i in (0, 2)], v=.8, var=.06)
s('verrou_leve', M(Z('frottement', 3, l=.34, f=(1400, 2600), larg=.5, g=-6), K(RP + 'metalClick', t=.3, r=.8)), v=.8)
s('verrou_clac', *[M(K(RP + 'metalClick', r=.7), K(I + 'impactMetal_light_00%d' % i, r=.7, g=-6, t=.02), bois('light', i, g=-8, t=.02)) for i in (0, 2)], v=.9, var=.05)
s('verrou_vide', *[M(K(RP + 'metalClick', r=1.25, g=-4), Z('frottement', 5 + i, l=.4, f=(1900, 3400, 2200), larg=.4, g=-8, _t=.05), K(RP + 'metalClick', r=1.1, t=.42, g=-7)) for i in (0, 1)], v=.7, var=.08)
s('verrou_ouvre', M(K(RP + 'metalClick', r=.85), K(RP + 'metalLatch', r=.9, t=.12, g=-3)), v=.75, var=.05)
s('chaise_prend', *[M(bois('light', i, r=.8), Z('frottement', 7 + i, l=.4, f=(320, 620, 420), g=-6)) for i in (0, 3)], v=.55, var=.1)
s('chaise_pose', *[M(bois('medium', i, r=.85), bois('light', i + 1, t=.07, g=-5, r=.9)) for i in (0, 2)], v=.6, var=.08)
s('chaise_cale', M(bois('medium', 1, r=.8), Z('frottement', 9, l=.3, f=(400, 900), g=-5, _t=.08), bois('heavy', 1, t=.33, g=1), K(RP + 'metalLatch', t=.36, g=-8, r=.7)), v=.75)
s('chaise_racle', *[E('3-118194-A', de=a, a=b, r=.82) for a, b in ((.3, 1.5), (2.1, 3.4))], v=.7, var=.06)
s('chaise_choc', *[M(bois('heavy', i), bois('medium', i, t=.09, g=-4), K(RP + 'metalLatch', t=.02, r=.7, g=-7)) for i in (0, 2, 4)], v=.95, var=.06)
# ── cuisine, frigo
s('frigo_ronron', Z('frigo', 2, l=21), boucle=1, v=.55, hp=40, l=18)
s('frigo_stop', Z('frigo_fin', 3), v=.8)
s('frigo_ouvre', M(K(R1 + 'microwave_door_open', r=.72), Z('frottement', 11, l=.3, f=(300, 900), g=-9), K(I + 'impactGlass_light_001', t=.22, g=-13, r=1.1)), v=.6)
s('frigo_ferme', M(K(R1 + 'microwave_door_close', r=.7), K(I + 'impactGlass_light_003', t=.06, g=-12, r=1.05), Z('boum', 5, l=.4, f=(110, 60), chute=.1, clac=.1, g=-7)), v=.65)
s('assiette', *[K(R1 + 'dishes_0%d' % i) for i in (1, 2, 3)], v=.55, var=.08)
s('film_papier', *[K(RP + 'bookFlip%d' % i, r=1.35, hp=900) for i in (1, 2)], v=.45, var=.12)
s('mange', M(K(R1 + 'dishes_04', g=-3), K(R1 + 'dishes_02', t=.7, r=1.15, g=-6), K('oga-rubberduck-creatures-80/eat_02', t=.35, g=-6, r=.9), K('oga-rubberduck-creatures-80/eat_02', t=1.2, g=-9, r=.84)), v=.55)
# ── papier, objets
s('papier', *[K(R1 + 'paper_0%d' % i) for i in (1, 2, 3)], v=.5, var=.1)
s('photo', *[K(RP + 'bookFlip%d' % i, r=1.1) for i in (1, 3)], v=.5, var=.08)
s('ramasse', K(RP + 'handleSmallLeather'), K(RP + 'handleSmallLeather2'), v=.55, var=.1)
s('interrupteur', *[K(U + 'switch%d' % i, r=.8) for i in (2, 7)], v=.5, var=.06)
s('lampe_clic', K(R1 + 'switch_01'), v=.45, var=.05)
s('tiroir', M(Z('frottement', 13, l=.7, f=(260, 700, 380), larg=.7, g=0), bois('light', 2, t=.66, g=-2), K(RP + 'handleCoins', t=.6, g=-12)), v=.55, var=.06)
s('tiroir_coince', *[M(bois('medium', i, r=.9), Z('frottement', 15 + i, l=.25, f=(500, 1200), g=-4, _t=.03), bois('light', i + 1, t=.22, g=-6)) for i in (0, 2)], v=.65, var=.08)
s('sous_lit', M(Z('frottement', 17, l=1.3, f=(500, 1100, 700), larg=1., g=0), K(RP + 'cloth2', t=.3, g=-3), bois('light', 0, t=.9, g=-12, r=.7)), v=.5)
s('cle_posee', M(K(MB + 'keys_0%d' % 2, g=0), bois('light', 1, t=.03, g=-9)), v=.5)
s('clefs', K(MB + 'keys_01'), K(MB + 'keys_04'), v=.45, var=.08)
s('disjoncteur_bas', M(K(R1 + 'switch_02', r=.6), bois('light', 0, g=-6)), v=.7)
s('disjoncteur_haut', M(K(R1 + 'switch_02', r=.7), Z('chute_courant', 4, l=.5, g=-12)), v=.75)
# ── volet, fenêtre, mains
LAM = [0, .07, .15, .22, .30, .37, .43, .5, .56, .62, .69, .77]
s('volet_roule', *[M(*coups(lambda i: K(I + 'impactPlank_medium_00%d' % (i % 5), r=1.25 + .06 * ((i * 7 + q) % 5)), LAM, [-3 - (i * 5 % 4) for i in range(12)]), Z('frottement', 19 + q, l=.95, f=(300, 800, 400), g=-7)) for q in (0, 1)], v=.6, var=.05)
s('volet_choc', *[M(K(I + 'impactPlank_medium_00%d' % i, r=.8), K(I + 'impactTin_medium_00%d' % i, r=.7, g=-9)) for i in (0, 3)], v=.8, var=.07)
s('volet_leve', M(*coups(lambda i: K(I + 'impactPlank_medium_00%d' % (i % 5), r=1.05 + .05 * (i % 3)), [0, .16, .3, .47, .6, .78], [-2, -5, -3, -6, -4, -6]), Z('frottement', 23, l=1., f=(260, 640, 420), g=-4)), v=.75, var=.05)
s('fenetre_leve', M(Z('frottement', 25, l=1.1, f=(400, 1100, 600), larg=.6, g=0), E('5-177779-A', de=.3, a=1.4, g=-9, r=1.1), K(I + 'impactGlass_light_002', t=.98, r=.6, g=-5)), v=.7, var=.05)
s('toc_vitre', *[E('3-170574-A', r=q) for q in (1., .93)], v=.75, var=.04)
s('toc_porte', E('2-140841-A'), E('3-144510-A', a=1.6), v=.8, var=.05)
s('doigts_vitre', *[M(*coups(lambda i: K(I + 'impactGlass_light_00%d' % (i % 5), r=.62 + .04 * i), T, [-2, -4, -3, -6, -5]), Z('couine', q, l=.9, coups=((.42, .4, 900, 1250),), g=-10)) for q, T in ((1, [0, .11, .2, .32, .5]), (2, [0, .14, .23, .38]))], v=.55, var=.07)
s('doigts_volet', *[M(*coups(lambda i: K(I + 'impactTin_medium_00%d' % (i % 5), r=.9 + .05 * i, hp=300), T, [-2, -4, -3, -6, -5, -7]), Z('frottement', 27, l=.8, f=(700, 1500, 900), g=-9)) for T in ([0, .13, .22, .37, .52, .7], [0, .16, .29, .4])], v=.55, var=.08)
s('main_bardage', Z('frottement', 29, l=5.2, f=(620, 980, 760, 1050, 700), larg=.8, planche=.42, e=((0, 0), (.05, 1), (.9, .8), (1, 0)), _lp=3800), Z('frottement', 31, l=4.6, f=(560, 900, 820, 640), larg=.8, planche=.38, _lp=3800), v=.7)
s('main_porte', Z('frottement', 33, l=1.4, f=(500, 800, 600), larg=.8, planche=.5, _lp=3200), v=.55)
s('essuie_vitre', Z('couine', 5, l=1.6, coups=((.05, .5, 820, 1200), (.75, .55, 1150, 760))), v=.42, var=.08)
s('souffle_simon', Z('souffle_v', 3, l=3., temps=((.05, 1.1, 'in'), (1.4, 1.35, 'out')), taille=1.15, rale=.12, trembl=.2), Z('souffle_v', 8, l=2.8, temps=((.05, .9, 'in'), (1.15, 1.4, 'out')), taille=1.12, rale=.08, trembl=.3), v=.4)
# ── présence de Simon : lame, nappe, cœur, choc
s('lame_mur', Z('racle', 3, l=4.8, planche=.42, _lp=6500), Z('racle', 8, l=4.2, planche=.38, _lp=6500), v=.6, var=.04)
s('lame_bois', *[M(K(I + 'impactMetal_heavy_00%d' % i, r=.62, g=-5), bois('medium', i, r=.7, t=.01), Z('racle', 20 + i, l=.7, planche=9, g=-11, _t=.05)) for i in (0, 2)], v=.5, var=.06)
s('presence', Z('presence_s', 3, l=27), boucle=1, v=.55, l=24)
s('coeur', M(*[Z('coeur_b', 3 + i, l=1., f=(56, 44), _t=.92 * i, g=0 if i % 2 else -1) for i in range(14)]), boucle=1, v=.5, l=9.2)  # dix battements justes : la boucle ne trébuche pas
s('piqure', Z('piqure_s', 4), Z('piqure_s', 9, f=370.), v=.55)
# ── pas
s('pas_parquet', *[K(R2 + 'footstep_wood_0%d' % i) for i in (1, 2, 3, 4)], v=.5, var=.14)
s('pas_carrelage', *[K(I + 'footstep_concrete_00%d' % i) for i in range(5)], v=.45, var=.14)
s('pas_planches', *[M(K(I + 'footstep_wood_00%d' % i, r=.85), bois('light', i, g=-9, r=.6)) for i in range(5)], v=.6, var=.12)
s('pas_terre', *[K(I + 'footstep_grass_00%d' % i, lp=2600) for i in range(5)], v=.5, var=.14)
s('pas_herbe', *[K(I + 'footstep_grass_00%d' % i) for i in range(5)], v=.45, var=.14)
s('pas_gravier', *[Z('gravier', i, l=.34, dens=700, e=((0, 0), (.06, 1), (.3, .35), (.5, .7), (1, 0)), grave=.5) for i in range(1, 7)], v=.55, var=.14)
# ── dehors
s('grillons', *[Z('grillons', 20 + i, l=20, n=4 + i % 2, f=(4300, 3900, 4650, 4100)[i]) for i in range(4)], boucle=1, v=.4, l=18)
s('nuit_dehors', M(E('1-51035-A', tapis=22, lp=1800, vie=[.12, 5]), E('2-104952-A', tapis=22, lp=900, g=-2, vie=[.09, 6]), E('1-57316-A', tapis=22, g=-15, vie=[.1, 4], hp=2500)), boucle=1, v=.5, l=19)
s('pluie_dehors', M(E('1-21189-A', tapis=22, vie=[.1, 2]), E('4-160999-A', tapis=22, g=-4)), boucle=1, v=.5, l=19)
s('pluie_toit', M(E('2-117625-A', tapis=22, lp=2600), E('2-72970-A', tapis=22, g=-4, lp=4200)), boucle=1, v=.5, l=19)
s('chien', M(E('2-122104-A', lp=2200)), M(E('2-122104-B', lp=2200)), v=.7)
s('barriere', M(E('4-160036-A', de=.4, a=2.2, r=.9), K(I + 'impactMetal_heavy_002', t=1.75, r=.8, g=-3), K(I + 'impactMetal_light_001', t=1.95, r=.7, g=-8)), v=.75)
s('klaxon_loin', E('4-176638-A', lp=1100, salle=[1.8, .5, .4]), v=.7)
s('transfo', M(Z('arc', 6, l=1.3, dens=110, chute=.8), Z('boum', 8, l=1.8, f=(90, 34), chute=.8, g=2)), v=.9)
s('courant_coupe', Z('chute_courant', 5), v=.75)
# ── voiture
s('moteur', E('3-154758-A', tapis=16, lp=2600, vie=[.4, 1.5]), boucle=1, v=.6, l=13)
s('moteur_demarre', E('4-201988-A', a=3.2, lp=3200), v=.7)
s('moteur_coupe', M(E('3-154758-A', a=.8, lp=2000, env=[[0, 1], [.3, .8], [.62, .15], [.8, 0]]), Z('boum', 9, l=.4, f=(70, 40), chute=.12, clac=.05, _t=.6, g=-5)), v=.7)
s('moteur_loin', E('5-243783-A', tapis=6, lp=420, env=[[0, 0], [2, .7], [3.6, 1], [6, 0]]), v=.6)
s('pneus_gravier', Z('gravier', 11, l=3.4, dens=900, grave=.5), Z('gravier', 12, l=2.8, dens=800, grave=.5), v=.7, var=.05)
s('pneus_mouilles', M(E('1-51036-A', tapis=5, lp=2400, env=[[0, .2], [1.5, 1], [3.5, .7], [5, 0]]), Z('gravier', 13, l=4.6, dens=300, grave=.2, g=-10)), v=.5)
s('portiere', M(K(R1 + 'slam_05', r=.8), Z('boum', 10, l=.5, f=(120, 58), chute=.12, clac=.3, g=-3), K(RP + 'metalLatch', t=.02, g=-9)), M(K(R1 + 'slam_06', r=.85), Z('boum', 14, l=.5, f=(115, 58), chute=.12, clac=.3, g=-3)), v=.75, var=.04)
# ── téléphone, répondeur, télévision, horloge
s('tel_sonne', Z('tel_cloche', 2), v=.65)
s('tel_decroche', M(K(R1 + 'switch_02', r=1.1), K(I + 'impactGeneric_light_001', t=.09, g=-6, r=1.2)), v=.6)
s('tel_raccroche', M(K(I + 'impactGeneric_light_003', r=.9), K(R1 + 'switch_02', t=.05, g=-4), Z('tel_cloche', 5, l=.5, d=.05, g=-15, _t=.05)), v=.65)
s('tel_tonalite', Z('tonalite', 1, l=2.2), v=.3)
s('tel_compose', Z('compose', 4), v=.35)
s('ligne_coupee', Z('tonalite', 2, l=3.9, trous=1., d=.5), v=.35)
s('rep_clic', M(K(R1 + 'switch_01', r=.85), K(RP + 'metalClick', t=.06, r=1.3, g=-10)), v=.6)
s('rep_bip', Z('ton_net', 3, l=.7, f=(1020,), d=.34, bois=.1, ech=.1), v=.4)
s('rep_coupe', M(K(R1 + 'switch_02'), Z('saute', 4, l=.3, g=-9, _t=.03), Z('tonalite', 3, l=1.6, trous=.5, d=.25, g=-10, _t=.3)), v=.55)
s('tele_ambiance', M(Z('brouhaha', 6, l=21, n=5, dist=.3, debit=3.9, _lp=2600, _hp=240), Z('mur_nuit', 7, l=21, g=-10)), boucle=1, v=.28, l=18)
s('tele_clic', M(K(U + 'switch5', r=.8), Z('tube_off', 3, l=.7, g=-6)), v=.5)
s('horloge_tic', M(*[E('4-188033-A', de=.95, a=1.6, t=i, r=1 if i % 2 else .9, g=0 if i % 2 else -2) for i in range(12)]), boucle=1, v=.4, l=8)
s('fond_maison', Z('mur_nuit', 3, l=22), boucle=1, v=.32, l=19)
s('tension', Z('nappe_peur', 5, l=34), v=.6, l=33)
# ── bande et interface
s('bande_saute', Z('saute', 1), Z('saute', 7, l=.42), v=.55, var=.08)
s('rembobine', Z('rembobinage', 2), v=.5)
s('ui_survol', K('interface-sounds/tick_001', lp=5000), v=.18)
s('ui_clic', K(U + 'click3', r=.85), v=.4)
s('ui_retour', K(U + 'click1', r=.75), v=.35)
# ── local audiovisuel
s('l_bouton', M(K(R1 + 'switch_02', r=.72), bois('light', 1, g=-8, t=.02)), v=.8)
s('l_moteur', Z('bobines', 4, l=4.2, f=14, grince=.8, _env=[[0, 0], [.3, .8], [1., .5], [1.5, 1], [2.4, .6], [3.6, .8], [4.2, 0]]), v=.5)
s('l_defile', Z('bobines', 6, l=14, f=31), boucle=1, v=.22, l=11)
s('l_tube', Z('tube', 2), v=.6)
s('l_tube_off', Z('tube_off', 2), v=.6)
s('l_glisse', *[Z('frottement', 40 + i, l=.32, f=(1300, 2400, 1700), larg=.5, rugueux=.7) for i in range(3)], v=.3, var=.12)
s('l_range', *[M(Z('frottement', 44 + i, l=.24, f=(2100, 1300), larg=.5), K(I + 'impactGeneric_light_00%d' % i, t=.2, g=-3)) for i in range(2)], v=.35, var=.1)
s('l_tourne', *[M(K(I + 'impactGeneric_light_00%d' % i, r=1.3), Z('frottement', 47 + i, l=.2, f=(1600, 2600), larg=.5, g=-6), K(I + 'impactGeneric_light_00%d' % (i + 1), t=.17, r=1.05, g=-4)) for i in (0, 2)], v=.4, var=.08)
s('l_insere', Z('avale', 2), v=.75)
s('l_ejecte', Z('crache', 2), v=.7)
s('l_nuit', M(Z('mur_nuit', 9, l=22, f=50), E('2-104952-B', tapis=22, lp=500, g=-7, vie=[.1, 5])), boucle=1, v=.38, l=19)
s('l_neon', Z('neon_b', 5, l=13, grain=.3, _lp=2600), boucle=1, v=.12, l=10)
s('l_neige', Z('parasites', 3, l=6, voix=0, coupures=3, bp=(500, 6500)), boucle=1, v=.12, l=4.5)
s('l_craque', *[E('5-177779-A', de=.2, a=1.5, r=.6 + .06 * i, lp=1800) for i in (0, 2)], v=.25, var=.1)
s('l_tasse', K(I + 'impactPlate_light_002', r=.9), v=.4)
# ════ refonte 0.2 (cassette 01)
G2 = 'oga-rubberduck-foley-100-v2/sfx100v2_'; BR = 'oga-rubberduck-breaking-75/bfh1_'
def bo(k, i, **o): return bois(k, i, fo=.08, **o)  # la queue des prises de bois est coupée net dans le recueil : on la fond
# ── rideaux de perles
s('perles', *[M(Z('perles_s', 60 + i, l=q, e=e, fils=18), K('casino-audio/dice-shake-%d' % i, r=.6, lp=5200, g=-7, a=q * .55), K(RP + 'cloth%d' % (2 + i % 2), r=.85, g=-15, t=.08)) for i, q, e in ((1, 1.7, ((0, .25), (.1, 1), (.4, .75), (.7, .25), (1, 0))), (2, 1.5, ((0, .5), (.08, 1), (.3, .6), (.55, .5), (1, 0))), (3, 1.9, ((0, .15), (.2, .9), (.35, 1), (.6, .35), (1, 0))))], v=.55, var=.1)
s('perles_bas', Z('perles_s', 71, l=4., e=((0, .95), (.3, .6), (.7, .28), (1, .1)), dens=60, fils=12, balance=.84), v=.32, var=.06)
# ── la signature de Simon : deux coups de phalange, puis le doigt de métal
PEAU = lambda i, **o: E(('2-114254-A', '3-154378-A')[i], de=(.725, .622)[i], a=(1.2, .9)[i], **o)
s('doigt_peau', PEAU(0), PEAU(1, r=.94), v=.7, var=.05)
s('doigt_metal', *[M(PEAU(i % 2, r=1.06, lp=1500, g=-5), Z('phalange', 80 + i, f=f, d=.085, coups=((0, 1.), (.021, .22)) if i == 1 else ((0, 1.),), g=0), bo('light', i, r=1.25, g=-9)) for i, f in enumerate((2280, 2190, 2390))], v=.72, var=.04)
s('doigt_verre', *[M(Z('phalange', 90 + i, f=f, d=.06, clic=1., g=0), K(I + 'impactGlass_light_00%d' % i, r=.72 + .03 * i, g=-3), Z('boum', 60 + i, l=.22, f=(260, 172), chute=.06, clac=.1, queue=.1, g=-6)) for i, f in enumerate((2480, 2620, 2390))], v=.72, var=.04)
# ── l'ancienne clé
s('cle_racle', Z('cle_grattee', 3), Z('cle_grattee', 8, l=1.6, gestes=((.08, .26, .9), (.52, .16, .6), (.86, .38, 1.)), f=2480.), v=.6, var=.05)
CT = ((0, 1.), (.185, .62), (.30, .38), (.372, .24), (.417, .15), (.446, .09))
s('cle_tombe', M(Z('cle_s', 4, l=.95, d=.12, coups=CT), *[bo('light', j % 5, r=1.35 + .04 * j, t=q, g=-4 - 4 * j) for j, (q, _) in enumerate(CT[:4])], Z('frottement', 61, l=.16, f=(3200, 2300), larg=.5, _t=.47, g=-17)), v=.5)
s('cle_posee_verre', M(Z('cle_s', 7, l=.7, f=2950., d=.10, coups=((0, .55), (.10, .8), (.128, .35), (.33, .12))), K(I + 'impactGlass_light_003', r=.8, t=.10, g=-11), bo('light', 2, r=1.1, t=.10, g=-8)), v=.42)
# ── armoire
s('armoire_ouvre', M(K(RP + 'metalLatch', r=1.15, g=-6), bo('light', 1, r=.75, t=.03, g=-7), E('2-70366-A', a=1.3, r=.86, t=.12, g=-2, env=[[0, .5], [.2, 1], [.9, .8], [1.3, 0]]), bo('light', 3, r=.62, t=1.42, g=-11)), v=.55, var=.05)
s('armoire_ferme', M(E('2-70366-A', a=.62, r=.98, inv=1, g=-7), K(MB + 'wood_close_01', r=.84, t=.52, g=0), K(RP + 'metalLatch', r=1.05, t=.56, g=-9)), v=.6, var=.05)
s('armoire_grince', M(*coups(lambda i: bo('light', i + 1, r=.72 + .05 * i), [0, .11, 1.02, 1.75], [-7, -11, -9, -13]), E('5-191497-A', de=.1, a=.6, r=.62, t=.18, g=-1, hp=150, env=[[0, 0], [.05, 1], [.6, .8], [.8, 0]]), E('5-191497-A', de=3.1, a=3.6, r=.58, t=1.12, g=-3, hp=150, env=[[0, 0], [.08, 1], [.6, .7], [.84, 0]]), K(RP + 'metalLatch', r=.9, t=1.78, g=-13), Z('frottement', 63, l=.5, f=(700, 1300, 900), larg=.6, planche=0, g=-15, _t=.02)), v=.5, var=.05)
# ── pas de l'étage et des escaliers
s('pas_moquette', *[M(K(I + 'footstep_carpet_00%d' % i, r=.85, lp=2600), Z('frottement', 65 + i, l=.2, f=(900, 1700, 800), larg=.7, g=-13, _t=.02)) for i in (0, 1, 3)], v=.36, var=.14)
CREUX = [(148, 2.2, 2), (310, 1.8, 11), (640, 1.4, 11), (1700, 1, 7), (4500, .8, -4)]
s('pas_escalier', *[M(K(I + 'footstep_wood_00%d' % i, r=.8, eq=CREUX), bo('heavy', i, r=1.05 + .05 * i, hp=240, eq=[(420, 1.2, 6)], g=1), bo('medium', i, r=.8 + .03 * i, hp=260, g=1), Z('boum', 66 + i, l=.4, f=(168, 118), chute=.10, clac=.05, queue=.15, g=-17), salle=[.3, .35, .25]) for i in range(4)], v=.6, var=.1, hp=85)
s('marche_grince', M(M(K(I + 'footstep_wood_004', r=.78, eq=CREUX), bo('heavy', 4, r=.75, g=-6), salle=[.3, .35, .25], g=-3), E('5-173568-A', de=.06, a=.68, r=.58, t=.06, g=0, hp=170, lp=4200, env=[[0, 0], [.12, 1], [.85, .9], [1.05, 0]]), E('3-101381-A', de=3.2, a=3.6, r=.7, t=1.02, g=-5, env=[[0, 1], [.3, .8], [.55, 0]]), bo('light', 0, r=.6, t=1.08, g=-8)), v=.72)
# ── orage, pluie, vent
s('tonnerre_loin', M(E('2-39443-A', de=1.6, lp=900, env=[[0, 0], [.9, 1], [2.4, .8], [3.4, 0]]), E('4-125071-A', de=1.2, lp=700, t=1.7, g=-2, env=[[0, 0], [1.2, 1], [3.8, 0]])), M(E('3-124600-A', de=1., hp=65, lp=1100, eq=[(190, 1, 5), (420, 1.2, 5)], env=[[0, 0], [.6, .8], [2.6, 1], [4, 0]]), E('2-39443-A', de=2., r=.7, lp=500, t=2.2, g=-5, env=[[0, 0], [1.5, 1], [4.2, 0]])), M(E('3-103051-A', de=1.3, lp=700, r=.85, env=[[0, 0], [1.2, 1], [2.6, .8], [4.3, 0]]), E('4-125070-A', de=.2, r=.65, lp=420, t=1.6, g=-3, env=[[0, 0], [1., 1], [5.2, 0]])), v=.5, var=.08, fo=1.2, hp=34, l=6.8)
s('tonnerre_pres', M(Z('dechirure', 4, l=1.8, g=-1), E('5-156999-A', de=1.17, t=.04, g=1, env=[[0, 1], [1.4, .9], [3.8, 0]]), Z('boum', 70, l=2.4, f=(74, 33), chute=1.5, clac=.1, queue=1., _t=.05, g=-1), E('4-125071-A', de=1.5, r=.7, lp=600, t=1.7, g=-7, env=[[0, 0], [1.2, 1], [4.8, 0]])), M(Z('dechirure', 9, l=1.8, coups=((0, .7), (.09, .4), (.16, 1.), (.31, .7), (.5, .3)), g=-1), E('4-156993-A', de=.69, t=.12, g=1, env=[[0, 1], [1.5, .9], [2.9, .4], [4.2, 0]]), Z('boum', 73, l=2.4, f=(80, 31), chute=1.6, clac=.1, queue=1., _t=.17, g=-1), E('2-39443-A', de=1.6, r=.72, lp=600, t=1.6, g=-6, env=[[0, 0], [1.2, 1], [4.6, 0]])), v=1, var=.05, fo=1.2)
s('pluie_vitre', M(E('2-117625-A', tapis=22, lp=2200, vie=[.1, 2], g=-3), Z('gouttes', 5, l=22, dens=30, g=0), Z('gouttes', 9, l=22, dens=5, f=(700, 1500), corps=1.2, g=-7)), boucle=1, v=.42, l=19)
s('vent_toit', M(Z('vent_siffle', 6, l=22, lo=150, hi=470, larg=.09, vie=.22, corps=.8, g=0), E('3-136608-A', tapis=22, lp=900, g=-5, vie=[.12, 4]), Z('pese', 8, l=22, f=48, e=((0, .6), (.2, .1), (.35, .8), (.5, .1), (.7, .7), (.85, .2), (1, .6)), g=-13)), boucle=1, v=.45, l=19)
# ── la porte que l'on retient, la vitre, la main de métal
s('porte_pousse', *[M(K(I + 'impactSoft_heavy_00%d' % i, r=.8 + .06 * i, fo=.1, g=0), bo('medium', i, r=.72, hp=160, g=1, t=.01), Z('pese', 80 + i, l=q, f=88 + 6 * i, _t=.03, g=-5), K(MB + 'wood_squeak_0%d' % j, r=.5, t=.16, g=1), E('1-51805-G', de=a, a=a + q * .4, r=.5, hp=140, lp=2400, t=.34, g=-3, env=[[0, 0], [.15, 1], [q * .6, .7], [q * .8, 0]]), *coups(lambda k: K(RP + 'metalLatch', r=.7 + .05 * k), [q * .42, q * .42 + .09], [-10, -14]), bo('light', i + 1, r=.62, t=q * .9, g=-9), Z('frottement', 81 + i, l=q * .7, f=(260, 520, 300), larg=.7, g=-13)) for i, j, q, a in ((0, 1, 1.5, 1.3), (1, 2, 1.25, .75), (2, 1, 1.75, 1.7))], v=.75, var=.07, hp=60)
s('porte_coup', *[M(K(MB + 'wood_slam_0%d' % j, r=.8, eq=[(320, 1.2, 9), (900, 1.4, 8)]), bo('heavy', i, r=.95, hp=220, eq=[(430, 1.2, 5)], g=3), bo('medium', i, r=.72, hp=220, g=3), Z('boum', 84 + i, l=.7, f=(128, 58), chute=.2, clac=.25, queue=.3, g=-3), *coups(lambda k: K(RP + 'metalLatch', r=.8 + .07 * k), [.05, .13, .24], [-5, -8, -11]), bo('light', i + 1, r=.8, t=.15, g=-7)) for i, j in ((0, 1), (3, 4))], v=1, var=.05, hp=48)
s('main_vitre', *[M(K(I + 'impactPunch_medium_00%d' % i, r=1.3, g=-1), Z('phalange', 86 + i, l=.1, f=1050, d=.012, clic=1.2, g=-7), Z('boum', 87 + i, l=.45, f=(215, 128), chute=.12, clac=.3, queue=.2, g=0), K(I + 'impactGlass_heavy_00%d' % i, r=.5, g=-7), Z('vitre_tremble', 88 + i, l=.42, f=31, e=((0, 1), (.3, .5), (1, 0)), _t=.03, g=-10)) for i in (0, 2)], v=.95, var=.05)
s('metal_force', *[M(Z('phalange', 92 + i, l=.5, f=1900, d=.05, coups=((0, .8), (.07, .6), (.13, .9), (.24, .5)) if i == 0 else ((0, .6), (.05, .9), (.16, .5), (.21, .8)), g=-3), Z('racle', 60 + i, l=q, planche=9, aigu=.6, e=((0, 0), (.12, .7), (.5, 1), (.8, .8), (1, 0)), _t=.22, g=-3), E(n, de=a, a=a + 1.2, r=.74, t=.45, g=-3, hp=150, env=[[0, 0], [.2, 1], [1.2, .9], [1.6, 0]]), Z('vitre_tremble', 94 + i, l=q, f=21, e=((0, 0), (.35, .4), (.75, 1), (1, 0)), _t=.3, g=-8), K(RP + 'metalLatch', r=.6, t=q + .12, g=-9)) for i, q, n, a in ((0, 1.7, '2-70367-A', .7), (1, 2., '2-70367-A', 1.75))], v=.75, var=.05)
s('metal_lache', *[M(Z('phalange', 96 + i, l=1., f=1750, d=.045, coups=c, clic=.6, g=-4), Z('phalange', 98 + i, l=.35, f=2450, d=.06, _t=u, g=0), K(I + 'impactGlass_light_00%d' % (i + 2), r=.7, t=u, g=-4), Z('boum', 62 + i, l=.2, f=(240, 165), chute=.05, clac=.05, queue=.1, _t=u, g=-9)) for i, c, u in ((0, ((0, .8), (.10, .6), (.23, .5), (.30, .3)), .62), (1, ((0, .7), (.14, .7), (.21, .4), (.40, .35), (.47, .2)), .78))], v=.6, var=.04)
# ── lumière et courant
s('lanterne_eteint', M(K(R1 + 'switch_01', r=.9), K(I + 'impactGlass_light_004', r=.92, t=.035, g=-8), Z('cle_s', 11, l=.3, f=1750., d=.09, coups=((0, .5), (.06, .3)), _t=.05, g=-10), Z('frottement', 67, l=.16, f=(2600, 900), larg=.6, _t=.04, g=-17)), v=.5, echo=.2)
s('interrupteur_simon', M(K(G2 + 'switch_01', r=.62, g=-7), Z('frottement', 69, l=.5, f=(900, 1500, 2100), larg=.4, rugueux=.8, e=((0, 0), (.3, .6), (.95, 1), (1, 0)), _t=.1, g=-17), K(R1 + 'switch_02', r=.58, t=.66), bo('light', 1, r=.8, t=.665, g=-9)), v=.6)
s('ampoule_claque', M(K(BR + 'glass_breaking_04', r=1.05), Z('boum', 74, l=.3, f=(230, 110), chute=.04, clac=1., queue=.1, g=-2), Z('arc', 12, l=.16, dens=420, chute=.05, corps=.3, g=-5), K(BR + 'glass_falling_01', r=1.2, t=.42, g=-9), Z('cle_s', 13, l=.6, f=4300., d=.08, coups=((0, .5), (.13, .3), (.2, .2)), _t=.75, g=-15)), v=.8, var=.05)
s('bourdon_courant', Z('ronfle', 3), boucle=1, v=.3, l=10)
s('courant_revient', M(Z('retour_courant', 4), K(R1 + 'switch_02', r=.5, g=-3)), v=.75)
# ── ce qui joue tout seul dans la maison
s('tourne_disque', Z('disque', 7), boucle=1, v=.42, l=14.4)
s('radio_cuisine', Z('ondes_courtes', 4), boucle=1, v=.3, l=16)
s('boombox', Z('boite_rythme', 5), boucle=1, v=.42, l=8)
s('arcade', Z('borne', 3), boucle=1, v=.24, l=12)
s('jouet_remonte', Z('jouet_s', 6), v=.45)
s('guitare_corde', *[Z('guitare', 3 + i, f=f, clair=.4 + .03 * i) for i, f in enumerate((109.1, 147.9, 194.6))], v=.5, fo=1.)
s('clavier_note', *[Z('clavier', 3 + i, f=f) for i, f in enumerate((220.6, 262.4, 311.9))], v=.45, fo=.4)
s('peluche_couine', Z('couineur', 4), v=.45, var=.08)
# ── cuisine, bains, entrée
s('grille_pain', M(K(R1 + 'metal_04', g=-4), K(G2 + 'switch_02', r=.7, t=.10), Z('frottement', 72, l=.18, f=(700, 1900), larg=.5, g=-8), Z('neon_b', 7, l=.9, grain=.2, _lp=1500, _t=.14, g=-20), K(R1 + 'spring_04', r=1.1, t=1.08, g=0), K(MB + 'metal_spring_01', r=1.2, t=1.09, g=-7), K(RP + 'metalClick', r=.8, t=1.07, g=-3)), v=.55, var=.04)
s('robinet', M(K(G2 + 'loop_water_01', tapis=14, hp=170, eq=[(520, 1.4, 5), (1450, 1.6, 4)]), K('oga-rubberduck-water-40/loop_water_01', tapis=14, g=-9, r=1.1, hp=260)), boucle=1, v=.4, l=10)
s('chasse_eau', K(R1 + 'toilet_01'), v=.55, fo=1.)
s('sonnette', Z('carillon', 5), v=.65)
# ── téléphone et répondeur
s('combine_pose', M(K(I + 'impactGeneric_light_002', r=.78), bo('light', 2, r=.85, t=.008, g=-4), K(I + 'impactGeneric_light_004', r=.95, t=.085, g=-7), Z('frottement', 75, l=.28, f=(1200, 2400, 1500), larg=.5, g=-16, _t=.12)), v=.5, var=.05)
s('hp_clic', M(K(G2 + 'switch_02', r=1.05), Z('ouvre_hp', 5, _t=.03, g=-6)), v=.55)
s('bip_fin', Z('bip_use', 6), v=.4)
# ── présence toute proche
s('souffle_porte', M(E('1-30709-A', a=3.05, r=.82, hp=90, lp=2300, eq=[(260, 1.2, 4)], env=[[0, 0], [.12, .7], [1.6, .6], [2.2, 1], [3.7, 0]]), Z('souffle_v', 14, l=3.5, temps=((.05, 1.3, 'in'), (2.05, 1.4, 'out')), taille=1.25, rale=.35, trembl=.15, _lp=1300, g=-13)), M(E('2-54961-A', a=3.15, r=.84, hp=90, lp=2100, eq=[(260, 1.2, 4)], env=[[0, .6], [.6, .8], [1., 1], [2.8, .7], [3.7, 0]]), Z('souffle_v', 21, l=3.6, temps=((.7, 2.4, 'out'),), taille=1.25, rale=.4, trembl=.25, _lp=1200, g=-13)), v=.42, fo=.4)
s('tissu_frotte', M(K(RP + 'cloth1', r=.9), Z('frottement', 77, l=.6, f=(600, 1300, 700), larg=.8, g=-10)), M(K(RP + 'cloth3', r=.82), Z('frottement', 78, l=.55, f=(800, 1500, 600), larg=.8, g=-10, _t=.05)), v=.36, var=.1)
s('corde_echelle', M(E('4-128659-A', de=.97, a=2.5, r=.62, lp=3400), K(MB + 'wood_cracking_02', r=.6, t=.3, g=-3), Z('pese', 85, l=2.2, f=70, g=-9), bo('medium', 2, r=.6, t=2.1, g=-5)), M(E('2-91912-A', de=3.3, a=4.1, r=.55, lp=3400), E('2-70367-A', de=.05, a=.62, r=.5, lp=2200, t=.55, g=-3), K(MB + 'wood_cracking_04', r=.62, t=1.5, g=-4), Z('pese', 89, l=1.9, f=64, g=-9)), v=.6, var=.06)
s('chute_objet', M(K(MB + 'wood_falling_05', r=.72, lp=2600), bo('heavy', 2, r=.7, g=-3), bo('medium', 1, r=.75, t=.42, g=-8), salle=[.5, .3, .25]), M(Z('bille', 7, _lp=3200), salle=[.5, .25, .25]), v=.65, var=.05)
