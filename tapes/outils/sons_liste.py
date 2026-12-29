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
