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
s('poignee_resiste', *[M(K(RP + 'metalLatch', r=.8), bois('heavy', i, g=-3, t=.05), Z('frottement', i, l=.35, f=(500, 900, 400), g=-13, _t=.02)) for i in (0, 2)], v=.8, var=.06)
s('verrou_leve', M(Z('frottement', 3, l=.34, f=(1400, 2600), larg=.5, g=-6), K(RP + 'metalClick', t=.3, r=.8)), v=.8)
s('verrou_clac', *[M(K(RP + 'metalClick', r=.7), K(I + 'impactMetal_light_00%d' % i, r=.7, g=-6, t=.02), bois('light', i, g=-8, t=.02)) for i in (0, 2)], v=.9, var=.05)
s('verrou_vide', *[M(K(RP + 'metalClick', r=1.25, g=-4), Z('frottement', 5 + i, l=.4, f=(1900, 3400, 2200), larg=.4, g=-8, _t=.05), K(RP + 'metalClick', r=1.1, t=.42, g=-7)) for i in (0, 1)], v=.7, var=.08)
s('verrou_ouvre', M(K(RP + 'metalClick', r=.85), K(RP + 'metalLatch', r=.9, t=.12, g=-3)), v=.75, var=.05)
s('chaise_racle', *[E('3-118194-A', de=a, a=b, r=.82) for a, b in ((.3, 1.5), (2.1, 3.4))], v=.7, var=.06)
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
s('sous_lit', M(Z('frottement', 17, l=1.3, f=(500, 1100, 700), larg=1., g=0), K(RP + 'cloth2', t=.3, g=-3), bois('light', 0, t=.9, g=-12, r=.7)), v=.5)
s('cle_posee', M(K(MB + 'keys_0%d' % 2, g=0), bois('light', 1, t=.03, g=-9)), v=.5)
s('clefs', K(MB + 'keys_01'), K(MB + 'keys_04'), v=.45, var=.08)
s('disjoncteur_bas', M(K(R1 + 'switch_02', r=.6), bois('light', 0, g=-6)), v=.7)
s('disjoncteur_haut', M(K(R1 + 'switch_02', r=.7), Z('chute_courant', 4, l=.5, g=-12)), v=.75)
# ── volet, fenêtre, mains
LAM = [0, .07, .15, .22, .30, .37, .43, .5, .56, .62, .69, .77]
s('volet_choc', *[M(K(I + 'impactPlank_medium_00%d' % i, r=.8), K(I + 'impactTin_medium_00%d' % i, r=.7, g=-9)) for i in (0, 3)], v=.8, var=.07)
s('fenetre_leve', M(Z('frottement', 25, l=1.1, f=(400, 1100, 600), larg=.6, g=0), E('5-177779-A', de=.3, a=1.4, g=-9, r=1.1), K(I + 'impactGlass_light_002', t=.98, r=.6, g=-5)), v=.7, var=.05)
s('toc_vitre', *[E('3-170574-A', r=q) for q in (1., .93)], v=.75, var=.04)
s('toc_porte', E('2-140841-A'), E('3-144510-A', a=1.6), v=.8, var=.05)
s('doigts_vitre', *[M(*coups(lambda i: K(I + 'impactGlass_light_00%d' % (i % 5), r=.62 + .04 * i), T, [-2, -4, -3, -6, -5]), Z('couine', q, l=.9, coups=((.42, .4, 900, 1250),), g=-10)) for q, T in ((1, [0, .11, .2, .32, .5]), (2, [0, .14, .23, .38]))], v=.55, var=.07)
s('main_bardage', Z('frottement', 29, l=5.2, f=(620, 980, 760, 1050, 700), larg=.8, planche=.42, e=((0, 0), (.05, 1), (.9, .8), (1, 0)), _lp=3800), Z('frottement', 31, l=4.6, f=(560, 900, 820, 640), larg=.8, planche=.38, _lp=3800), v=.7)
s('main_porte', Z('frottement', 33, l=1.4, f=(500, 800, 600), larg=.8, planche=.5, _lp=3200), v=.55)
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
s('pas_herbe', *[K(I + 'footstep_grass_00%d' % i) for i in range(5)], v=.45, var=.14)
s('pas_gravier', *[Z('gravier', i, l=.34, dens=700, e=((0, 0), (.06, 1), (.3, .35), (.5, .7), (1, 0)), grave=.5) for i in range(1, 7)], v=.55, var=.14)
# ── dehors
s('grillons', *[Z('grillons', 20 + i, l=20, n=4 + i % 2, f=(4300, 3900, 4650, 4100)[i]) for i in range(4)], boucle=1, v=.4, l=18)
s('nuit_dehors', M(E('1-51035-A', tapis=22, lp=1800, vie=[.12, 5]), E('2-104952-A', tapis=22, lp=900, g=-2, vie=[.09, 6]), E('1-57316-A', tapis=22, g=-15, vie=[.1, 4], hp=2500)), boucle=1, v=.5, l=19)
s('pluie_dehors', M(E('1-21189-A', tapis=22, vie=[.1, 2]), E('4-160999-A', tapis=22, g=-4)), boucle=1, v=.5, l=19)
s('pluie_toit', M(E('2-117625-A', tapis=22, lp=2600), E('2-72970-A', tapis=22, g=-4, lp=4200)), boucle=1, v=.5, l=19)
s('klaxon_loin', E('4-176638-A', lp=1100, salle=[1.8, .5, .4]), v=.7)
s('transfo', M(Z('arc', 6, l=1.3, dens=110, chute=.8), Z('boum', 8, l=1.8, f=(90, 34), chute=.8, g=2)), v=.9)
s('courant_coupe', Z('chute_courant', 5), v=.75)
# ── voiture
s('moteur', E('3-154758-A', tapis=16, lp=2600, vie=[.4, 1.5]), boucle=1, v=.6, l=13)
s('moteur_demarre', E('4-201988-A', a=3.2, lp=3200), v=.7)
s('moteur_coupe', M(E('3-154758-A', a=.8, lp=2000, env=[[0, 1], [.3, .8], [.62, .15], [.8, 0]]), Z('boum', 9, l=.4, f=(70, 40), chute=.12, clac=.05, _t=.6, g=-5)), v=.7)
s('moteur_loin', E('5-243783-A', tapis=6, lp=420, env=[[0, 0], [2, .7], [3.6, 1], [6, 0]]), v=.6)
s('pneus_gravier', Z('gravier', 11, l=3.4, dens=900, grave=.5), Z('gravier', 12, l=2.8, dens=800, grave=.5), v=.7, var=.05)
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
# ════ refonte 0.2 (cassette 01)
G2 = 'oga-rubberduck-foley-100-v2/sfx100v2_'; BR = 'oga-rubberduck-breaking-75/bfh1_'
def bo(k, i, **o): return bois(k, i, fo=.08, **o)  # la queue des prises de bois est coupée net dans le recueil : on la fond
# ── rideaux de perles
s('perles', *[M(Z('perles_s', 60 + i, l=q, e=e, fils=18), K('casino-audio/dice-shake-%d' % i, r=.6, lp=5200, g=-7, a=q * .55), K(RP + 'cloth%d' % (2 + i % 2), r=.85, g=-15, t=.08)) for i, q, e in ((1, 1.7, ((0, .25), (.1, 1), (.4, .75), (.7, .25), (1, 0))), (2, 1.5, ((0, .5), (.08, 1), (.3, .6), (.55, .5), (1, 0))), (3, 1.9, ((0, .15), (.2, .9), (.35, 1), (.6, .35), (1, 0))))], v=.55, var=.1)
# ── la signature de Simon : deux coups de phalange, puis le doigt de métal
PEAU = lambda i, **o: E(('2-114254-A', '3-154378-A')[i], de=(.725, .622)[i], a=(1.2, .9)[i], **o)
s('doigt_metal', *[M(PEAU(i % 2, r=1.06, lp=1500, g=-5), Z('phalange', 80 + i, f=f, d=.085, coups=((0, 1.), (.021, .22)) if i == 1 else ((0, 1.),), g=0), bo('light', i, r=1.25, g=-9)) for i, f in enumerate((2280, 2190, 2390))], v=.72, var=.04)
s('doigt_verre', *[M(Z('phalange', 90 + i, f=f, d=.06, clic=1., g=0), K(I + 'impactGlass_light_00%d' % i, r=.72 + .03 * i, g=-3), Z('boum', 60 + i, l=.22, f=(260, 172), chute=.06, clac=.1, queue=.1, g=-6)) for i, f in enumerate((2480, 2620, 2390))], v=.72, var=.04)
# ── l'ancienne clé
s('cle_racle', Z('cle_grattee', 3), Z('cle_grattee', 8, l=1.6, gestes=((.08, .26, .9), (.52, .16, .6), (.86, .38, 1.)), f=2480.), v=.6, var=.05)
CT = ((0, 1.), (.185, .62), (.30, .38), (.372, .24), (.417, .15), (.446, .09))
s('cle_tombe', M(Z('cle_s', 4, l=.95, d=.12, coups=CT), *[bo('light', j % 5, r=1.35 + .04 * j, t=q, g=-4 - 4 * j) for j, (q, _) in enumerate(CT[:4])], Z('frottement', 61, l=.16, f=(3200, 2300), larg=.5, _t=.47, g=-17)), v=.5)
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
s('courant_revient', M(Z('retour_courant', 4), K(R1 + 'switch_02', r=.5, g=-3)), v=.75)
# ── ce qui joue tout seul dans la maison
s('tourne_disque', Z('disque', 7), boucle=1, v=.42, l=14.4)
s('radio_cuisine', Z('ondes_courtes', 4), boucle=1, v=.3, l=16)
s('boombox', Z('boite_rythme', 5), boucle=1, v=.42, l=8)
s('arcade', Z('borne', 3), boucle=1, v=.24, l=12)
s('jouet_remonte', Z('jouet_s', 6), v=.45)
s('guitare_corde', *[Z('guitare', 3 + i, f=f, clair=.4 + .03 * i) for i, f in enumerate((109.1, 147.9, 194.6))], v=.5, fo=1.)
s('clavier_note', *[Z('clavier', 3 + i, f=f) for i, f in enumerate((220.6, 262.4, 311.9))], v=.45, fo=.4)
s('peluche_danse', Z('galop_papier', 11), tour=14.545454545, fixe=1, boucle=1, st=1, v=.8, kb=96)
s('peluche_couine', Z('couineur', 4), v=.45, var=.08)
# ── cuisine, bains, entrée
s('grille_pain', M(K(R1 + 'metal_04', g=-4), K(G2 + 'switch_02', r=.7, t=.10), Z('frottement', 72, l=.18, f=(700, 1900), larg=.5, g=-8), Z('neon_b', 7, l=.9, grain=.2, _lp=1500, _t=.14, g=-20), K(R1 + 'spring_04', r=1.1, t=1.08, g=0), K(MB + 'metal_spring_01', r=1.2, t=1.09, g=-7), K(RP + 'metalClick', r=.8, t=1.07, g=-3)), v=.55, var=.04)
s('robinet', M(K(G2 + 'loop_water_01', tapis=14, hp=170, eq=[(520, 1.4, 5), (1450, 1.6, 4)]), K('oga-rubberduck-water-40/loop_water_01', tapis=14, g=-9, r=1.1, hp=260)), boucle=1, v=.4, l=10)
s('chasse_eau', K(R1 + 'toilet_01'), v=.55, fo=1.)
s('sonnette', Z('carillon', 5), v=.65)
# ── téléphone et répondeur
s('hp_clic', M(K(G2 + 'switch_02', r=1.05), Z('ouvre_hp', 5, _t=.03, g=-6)), v=.55)
s('bip_fin', Z('bip_use', 6), v=.4)
# ── présence toute proche
s('souffle_porte', M(E('1-30709-A', a=3.05, r=.82, hp=90, lp=2300, eq=[(260, 1.2, 4)], env=[[0, 0], [.12, .7], [1.6, .6], [2.2, 1], [3.7, 0]]), Z('souffle_v', 14, l=3.5, temps=((.05, 1.3, 'in'), (2.05, 1.4, 'out')), taille=1.25, rale=.35, trembl=.15, _lp=1300, g=-13)), M(E('2-54961-A', a=3.15, r=.84, hp=90, lp=2100, eq=[(260, 1.2, 4)], env=[[0, .6], [.6, .8], [1., 1], [2.8, .7], [3.7, 0]]), Z('souffle_v', 21, l=3.6, temps=((.7, 2.4, 'out'),), taille=1.25, rale=.4, trembl=.25, _lp=1200, g=-13)), v=.42, fo=.4)
s('tissu_frotte', M(K(RP + 'cloth1', r=.9), Z('frottement', 77, l=.6, f=(600, 1300, 700), larg=.8, g=-10)), M(K(RP + 'cloth3', r=.82), Z('frottement', 78, l=.55, f=(800, 1500, 600), larg=.8, g=-10, _t=.05)), v=.36, var=.1)
s('chute_objet', M(K(MB + 'wood_falling_05', r=.72, lp=2600), bo('heavy', 2, r=.7, g=-3), bo('medium', 1, r=.75, t=.42, g=-8), salle=[.5, .3, .25]), M(Z('bille', 7, _lp=3200), salle=[.5, .25, .25]), v=.65, var=.05)

# ════ version slasher 0.3 : le tueur, la joueuse, les sursauts, la maison qui se retourne, l'intro
# Options de plus (outils/sons.py) : plein, l'attaque monte à -1 dB ; tour, durée exacte d'une boucle faite d'événements ; large, deux tirages pour deux oreilles ; mus + boucle, musique coupée sur la mesure ; pic, instant approché du choc quand un élan le précède (sons.json donne l'instant mesuré, son par son) ; gf, niveau en dB.
import numpy as np
import sons_synthese as Y
def s(n, *c, **d): S[n] = (list(c), {'serre': 1, **d})  # serre : la fin inaudible est coupée
from sons_synthese import SR, son, T as TT, norme, norme_e, passe, bruit, lent, masque, bande, bas, sature, scie, choeur, modes, ajoute, boum, archets, pose, sec
son(sec)
W = MB; CR = 'oga-rubberduck-creatures-80/'; C2 = 'oga-rubberduck-creatures-80-v2/'; RB = 'oga-rubberduck-rpg-80/'; SF = 'oga-rubberduck-scifi-50/'; SK = 'sci-fi-sounds/'; IF = 'interface-sounds/'
def D(ch, qui, lot, **o): return {'local': 'legerdo/open-game-sfx-index/audio/' + ch, 'title': ch.split('/')[-1], 'creator': qui, 'via': 'opengameart.org', 'licence': 'CC0', 'lot': lot, **o}
def AD(n, **o): return D('oga-rpg-pack/RPG Sound Pack/' + n + '.wav', 'artisticdude', 'RPG sound pack', **o)
def QB(i, **o): return D('oga-hits-punches/hits/hit%02d.mp3.flac' % i, 'qubodup', '37 hits/punches', **o)
def SW(i, **o): return D('oga-battle/battle_sound_effects/swish_%d.wav' % i, 'Ogrebane', 'battle sound effects', **o)
def TW(n, **o): return D('oga-footsteps/' + n + '.ogg', 'TinyWorlds', 'different steps on wood, stone, leaves, gravel and mud', **o)
def FP(ch, qui, **o): return {'local': '0lhi/freepd/' + ch + '.mp3', 'title': ch.split('/')[-1], 'creator': qui, 'via': 'freepd.com', 'licence': 'CC0', **o}
@son
def bande_arret(r, l=1.5, f=196., force_=1.):  # la bande cale : tout ce qu'elle portait ralentit, descend, pleure et s'arrête
    n = int(l * SR); t = np.linspace(0, 1, n); v = np.maximum(0, 1 - t ** .8) ** 1.25 * (1 + .05 * np.sin(2 * np.pi * 7 * t * l) * t); s = archets(r, l * .9 + .3, f, (0, 1, 6, 11), .004, 3., 6000, .8) * .8; m = len(s); s = norme_e(s) + .5 * norme_e(bruit(r, m, -2)) + .7 * norme_e(scie(np.full(m, 58.))) + .35 * np.sin(2 * np.pi * 1000 * np.arange(m) / SR); p = np.cumsum(v); p = p / max(1., p[-1] / (m - 2)); o = np.interp(p, np.arange(m), s) * np.clip(v * 3, 0, 1)
    return sature(norme_e(o * (.4 + .6 * v)), 1.8 * force_) + .02 * r.standard_normal(n)
@son
def cuivre(r, l=2., f=55., notes=(0, 7, 12), att=.02, tenue=.35, chute=1.1, clair=3200, chute_ton=-1.5):  # cuivres graves soufflés à fond : le timbre s'ouvre avec la force, la note plie en retombant
    n = int(l * SR); t = TT(l)[:n]; e = np.minimum(1, t / att) * np.exp(-np.maximum(0, t - tenue) * 3.2 / chute); o = np.zeros(n)
    for i, k in enumerate(notes): o += choeur(r, f * 2 ** ((k + chute_ton * np.clip((t - tenue) / l, 0, 1) ** 1.3 + .35 * np.exp(-t / .03)) / 12), 5, 11, 2.) / (1 + .2 * i)
    o = norme_e(o) * (1 + .10 * np.sin(2 * np.pi * 27 * t)); o = masque(o, lambda q, h: 1 / np.sqrt(1 + (h / (240 + (clair - 240) * np.interp(q, np.linspace(0, 1, 64), e[np.linspace(0, n - 1, 64).astype(int)]) ** .8)) ** 5), 1024); o = Y.cloches_eq(o, (240, 1.2, 4), (620, 1.5, 5), (1250, 1.6, 4)); return sature(norme_e(o) * e, 3.2, .12)
@son
def manche(r, l=.9, f=21., fs=(131, 197, 338, 611), d=.17):  # le fer reste planté, le manche vibre
    t = TT(l); e = np.exp(-t / d); b = .5 + .5 * np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * t / l)) / SR); return sum(np.sin(2 * np.pi * h * t * (1 + .004 * b) + r.uniform(0, 6)) * np.exp(-t * i * 3) / (1 + .6 * i) for i, h in enumerate(fs)) * e * b ** 1.5 + .9 * norme_e(passe(r.standard_normal(len(t)), 180, 1300)) * e * b ** 5
@son
def lame_nue(r, l=1.2, f=1240., d=.5):  # un fer de hache qui sonne : partiels faux, courts, sans joliesse
    return modes(r, l, [f, f * 1.47, f * 2.09, f * 2.71, f * 3.9, f * .41], [d, d * .8, d * .6, d * .45, d * .3, d * .5], [1, .7, .6, .5, .3, .5], .01) * np.minimum(1, TT(l) / .0008)
# ── la hache : porte (trois états du bois), porte défoncée, mur
HB = dict(sat=1.5, salle=[.9, .17, .42])
s('hache_porte', *[M(K(RP + 'chop', r=q, pic=.010, g=1), K(W + 'wood_hit_04', r=.86, pic=.012, g=1), bois('heavy', i, r=.72, pic=.012, fo=.08, g=2), Z('boum', 100 + i, l=.6, f=(150, 52), chute=.2, clac=.8, queue=.5, g=1), K(BR + 'wood_breaking_0%d' % j, r=.8, pic=.03 + .02 * n, g=-1 + n), K(W + 'wood_breaking_0%d' % (1 + n % 2), r=.74, t=.02, g=-3 + 2 * n), Z('lame_nue', 3 + i, l=.7, f=1090 + 90 * n, d=.22, _t=.008, g=-9), K(W + 'wood_cracking_0%d' % (2 + n), r=.66, t=.13 + .03 * n, g=-3), K(RP + 'metalLatch', r=.72, t=.07, g=-8), K(RP + 'metalLatch', r=.8, t=.16, g=-12), K(W + 'wood_falling_03', r=.95, t=.30, g=-8 + n), K(W + 'wood_squeak_0%d' % (1 + n % 2), r=.62, t=.60, g=-11), **HB) for n, (i, j, q) in enumerate(((3, 3, .74), (4, 4, .68), (0, 3, .63)))], v=1, var=.05, plein=1, l=1.5, fo=.4)
s('porte_eclate', M(K(W + 'wood_breaking_02', r=.7, pic=.01, g=2), K(R1 + 'slam_02', r=.8, pic=.012, g=2), Z('boum', 111, l=1.3, f=(130, 36), chute=.55, clac=.9, queue=.8, g=4), K(BR + 'breaking_01', r=.74, t=.01, g=1), K(W + 'wood_breaking_01', r=.6, t=.07, g=2), bois('heavy', 2, r=.6, t=.05, fo=.08, g=0), K(BR + 'wood_breaking_03', r=.7, t=.16, g=0), K(BR + 'wood_falling_01', r=.8, t=.24, g=1), K(RP + 'metalLatch', r=.6, t=.2, g=-4), K(W + 'metal_hit_04', r=.8, t=.33, g=-10), K(BR + 'falling_04', r=.8, t=.42, g=-1), K(W + 'wood_falling_06', r=.8, t=.66, g=-4), K(W + 'wood_falling_05', r=.78, t=.98, g=-6), K(BR + 'wood_falling_02', r=.72, t=1.45, g=-10), Z('gravier', 51, l=1.5, dens=130, e=((0, 1), (.4, .5), (1, 0)), _t=.4, _hp=900, g=-14), sat=1.6, salle=[1.2, .2, .45]), v=1, plein=1, l=2.9, fo=.7)
s('hache_mur', M(K(RP + 'chop', r=.6, pic=.010, g=2), K(I + 'impactPlank_medium_001', r=.62, pic=.012, g=2), QB(7, r=.8, pic=.012, g=0), Z('boum', 113, l=.8, f=(170, 44), chute=.26, clac=1., queue=.6, g=3), Z('lame_nue', 9, l=1.3, f=905, d=.42, _t=.006, g=-3), Z('manche', 4, l=1.1, f=19., _t=.03, g=-7), K(BR + 'rock_breaking_02', r=.95, t=.03, g=-3), K(BR + 'rock_falling_08', r=1.1, t=.22, g=-8), K(BR + 'rock_falling_05', r=1.25, t=.62, g=-13), K(W + 'wood_cracking_04', r=.7, t=.09, g=-5), sat=1.6, salle=[.8, .15, .4]), v=1, plein=1, l=1.9, fo=.6)
s('hache_siffle', M(Z('whoosh', 21, l=.62, f=(150, 980, 220), larg=.6, pic=.56, corps=1.5, sifflet=.12, g=2), AD('battle/swing', r=.52, pic=.33, g=-3), SW(3, r=.6, pic=.35, g=-4), K(RP + 'cloth2', r=.8, g=-13)), M(Z('whoosh', 22, l=.58, f=(170, 1080, 200), larg=.6, pic=.58, corps=1.5, sifflet=.12, g=2), AD('battle/swing2', r=.5, pic=.33, g=-3), SW(2, r=.6, pic=.34, g=-4), K(RP + 'cloth3', r=.8, g=-13)), v=.85, var=.06, gf=2, pic=.34)
s('hache_touche', *[M(QB(n, r=.72, pic=.006, g=1), K(I + 'impactPunch_heavy_00%d' % i, r=.72, pic=.006, g=1), K(I + 'impactSoft_heavy_00%d' % i, r=.7, pic=.008, g=2), Z('boum', 115 + i, l=.9, f=(140, 40), chute=.36, clac=.5, queue=.6, g=3), AD('inventory/cloth-heavy', r=.8, t=.03, g=-7), bois('heavy', i, r=.55, lp=700, t=.02, fo=.08, g=-3), Z('lame_nue', 12 + i, l=.5, f=760, d=.12, _t=.004, g=-13), sat=1.7, eq=[(420, 1., 6 - 2 * (i - 1)), (1300, 1., 6 - 2 * (i - 1))], salle=[.5, .12, .3]) for i, n in ((1, 2), (2, 8))], v=1, var=.05, plein=1, l=1.1, fo=.35)
s('hache_traine', Z('racle', 33, l=17.6, planche=.44, e=((0, 1), (1, 1)), modes=((338, 16), (905, 24), (1512, 28), (2410, 30), (3560, 28)), aigu=.4, _lp=5200), boucle=1, v=.9, l=14)
# ── ses pas : talon ferré, semelle qui se pose après coup, boucle qui tinte. Personne d'autre ne marche comme ça
def botte(i, corps, semelle, **o): return M(*corps, Z('boum', 120 + i, l=.42, f=(118 - 3 * i, 52), chute=.12, clac=.25, queue=.35, sale=.8, g=0), *semelle, K(RP + 'metalClick', r=.62 + .05 * i, a=.14, t=.045 + .012 * i, g=-14), K(RP + 'handleSmallLeather' + ('2' if i % 2 else ''), r=.7, t=.05, g=-14), sat=1.5, **{'eq': [(300, 1., 5), (760, 1.3, 3)], **o})
s('pas_tueur_bois', *[botte(i, [bois('heavy', i, r=.60 + .02 * i, eq=CREUX, fo=.08, pic=.012, g=2), K(I + 'footstep_wood_00%d' % i, r=.62, eq=CREUX, pic=.012, g=0)], [K(I + 'footstep_wood_00%d' % (i + 1), r=.56, t=.135 + .015 * i, g=-3), bois('medium', i, r=.6, t=.14 + .015 * i, fo=.08, g=-6)] + ([K(W + 'wood_squeak_0%d' % (1 + i // 2), r=.55, t=.2, g=-13)] if i % 2 else []), eq=[(330, .8, 11), (820, 1., 11), (1900, 1., 9)], salle=[.35, .16, .3]) for i in range(4)], v=.95, var=.06, l=.75)
s('pas_tueur_dur', *[botte(i, [K(I + 'footstep_concrete_00%d' % i, r=.6, pic=.010, g=2), K(I + 'impactMetal_light_00%d' % i, r=.55, pic=.010, lp=3500, g=-8), K(I + 'impactGeneric_light_00%d' % i, r=.55, pic=.012, g=-4)], [K(I + 'footstep_concrete_00%d' % (i + 1), r=.55, t=.14 + .012 * i, g=-3)], salle=[.55, .24, .5]) for i in range(4)], v=.95, var=.06, l=.8)
s('pas_tueur_mou', *[botte(i, [K(I + 'footstep_carpet_00%d' % i, r=.62, pic=.02, g=1), K(I + 'impactSoft_heavy_00%d' % i, r=.62, pic=.014, g=1), bois('heavy', i, r=.52, lp=500, pic=.014, fo=.08, g=-2)], [K(I + 'footstep_carpet_00%d' % (i + 1), r=.55, t=.15 + .012 * i, g=-3)], salle=[.3, .12, .2]) for i in range(4)], v=.95, var=.06, l=.7)
s('pas_tueur_dehors', *[botte(i, [K(I + 'footstep_grass_00%d' % i, r=.6, pic=.018, g=1), TW('mud02', r=.72 + .05 * i, pic=.02, g=-2), K(I + 'impactSoft_heavy_00%d' % i, r=.66, pic=.014, g=1)], [Z('gravier', 130 + i, l=.36, dens=420, e=((0, 0), (.1, 1), (.5, .5), (1, 0)), grave=.6, _t=.10, g=-6), K(I + 'footstep_grass_00%d' % (i + 1), r=.56, t=.16 + .012 * i, g=-3)], salle=[.2, .05, .2]) for i in range(4)], v=.95, var=.07, l=.75)
s('traine_metal', *[M(Z('racle', 70 + i, l=q, planche=9, aigu=.7, modes=((520, 18), (1390, 26), (2230, 30), (3310, 30), (4700, 26)), e=((0, 0), (.15, .7), (.8, 1), (1, 0)), g=0), K(I + 'footstep_wood_00%d' % i, r=.5, lp=900, t=.03, g=-10), K(W + 'metal_hit_0%d' % (3 - 2 * (i % 2)), r=.72, t=q - .03, g=-1), K(I + 'impactMetal_medium_00%d' % i, r=.66, t=q - .02, g=-2), Z('servo', 61 + i, l=.32, f=(210, 380, 250), grain=.3, _t=q + .03, g=-14), K(RP + 'metalLatch', r=.66, t=q + .19, g=-12), Z('boum', 125 + i, l=.35, f=(110, 50), chute=.1, clac=.2, _t=q - .02, g=-2), salle=[.35, .15, .4]) for i, q in ((0, .46), (1, .58), (2, .38))], v=.75, var=.06)
# ── son souffle
HO = lambda de, a, **o: E('5-260164-A', de=de, a=a, **o)
s('respire_tueur', M(*[x for i, (t, r_, g) in enumerate(((0, .86, 0), (4.5, .82, -1), (9.1, .88, .5))) for x in (HO(0, 1.04, r=r_, t=t + .1, g=g - 5, lp=1700, fi=.12, fo=.2), HO(1.24, 3.0, r=r_ * .98, t=t + 1.5, g=g, lp=1500, fi=.05, fo=.5), Z('souffle_v', 40 + i, l=2.2, temps=((.02, 2.1, 'out'),), taille=1.45, rale=.55, trembl=.12, _t=t + 1.5, _lp=1100, g=g - 10))], hp=70), tour=13.6, boucle=1, v=.6, echo=.25)
s('tueur_expire', M(HO(1.25, 2.55, r=.95, hp=140, eq=[(320, 1.4, 5), (950, 1.6, -6), (2100, 1.2, 4)], fo=.6, g=0), Z('souffle_v', 47, l=1.3, temps=((.0, 1.25, 'out'),), taille=1.2, rale=.18, v='eu', _hp=160, g=-8), K(CR + 'nose', r=.8, a=.2, hp=200, g=-16)), M(HO(4.02, 5., r=.9, hp=140, eq=[(320, 1.4, 5), (950, 1.6, -6), (2100, 1.2, 4)], fo=.5, g=0), Z('souffle_v', 48, l=1.2, temps=((.0, 1.1, 'out'),), taille=1.2, rale=.18, v='eu', _hp=160, g=-8)), v=.7, var=.05, echo=.2, l=1.5, fo=.5)
# ── poursuite : seize mesures sans mélodie, cordes serrées et tambours ; poursuite_2, l'autre, à 120 ; poursuite_fin, la vraie fin du morceau
s('poursuite', FP('Epic/Assassin', 'Rafael Krux', de=36.825, a=88.025), mus=1, boucle=1, v=.85, gf=3, kb=88)
s('poursuite_2', FP('Scoring/Final Step', 'Rafael Krux', de=23.168, a=71.168), mus=1, boucle=1, v=.85, gf=2, kb=80)
s('poursuite_fin', M(FP('Epic/Assassin', 'Rafael Krux', de=177.48, a=184.5, g=0), Z('boum', 140, l=2.6, f=(96, 28), chute=1.2, clac=.3, queue=.8, g=-1), Z('archets', 23, l=4.5, f=98, notes=(0, 1, 6), att=.05, chute=3.2, clair=1800, glisse=-2.5, g=-9)), mus=1, v=.85, gf=-3.5, l=5.5, fo=2.5)
s('mort', M(M(K(RP + 'chop', r=.62, pic=.005, g=2), QB(2, r=.7, pic=.005, g=1), K(I + 'impactSoft_heavy_003', r=.65, pic=.007, g=2), Z('boum', 150, l=1., f=(150, 34), chute=.6, clac=.9, queue=.8, g=4), K(W + 'wood_breaking_02', r=.6, g=-3), Z('archets', 25, l=.6, f=370, notes=(0, 1, 6, 13), chute=.8, g=-3), env=[[0, 1], [.26, .9], [.275, 0], [2, 0]], a=.3, g=3), Z('bande_arret', 5, l=1.35, f=185., _t=.275, g=0), K(R1 + 'switch_02', r=.55, t=1.72, g=-6), bois('light', 0, r=.7, t=1.73, fo=.08, g=-9), sat=1.6), v=1, plein=1, l=2.05, fo=.05)
# ── la joueuse : du souffle, presque pas de voix, pour aller à tout le monde
def fond(L, x=1.): return [[0, 0], [x * .25, .383], [x * .5, .707], [x * .75, .924], [x, 1], [L, 1], [L + x * .25, .924], [L + x * .5, .707], [L + x * .75, .383], [L + x, 0]]  # une matière continue sous une boucle à « tour » : ce qui dépasse retombe en fondu
PA = lambda de, a, **o: E('3-112557-A', de=de, a=a, hp=190, fi=.03, fo=.05, **o); PB = lambda de, a, **o: E('3-112557-B', de=de, a=a, hp=190, fi=.03, fo=.05, **o)
s('halete', M(PA(2.95, 4.78, t=0), PB(.05, 1.93, t=1.86, g=1), PA(3.67, 4.78, t=3.78, r=.96, g=-1), PB(.54, 1.93, t=4.95, r=1.05, g=1), PA(2.95, 4.38, t=6.30, r=1.03, g=0)), tour=7.72, boucle=1, v=.5)
s('souffle_retenu', M(E('5-234335-A', de=.27, a=.72, hp=200, r=.92, env=[[0, 1], [.36, 1], [.42, 0]]), K(C2 + 'human_03', r=.86, a=.09, lp=1400, t=.40, g=-9), K(RP + 'cloth3', t=.12, g=-15)), v=.5, var=.04, l=.65)
s('souffle_relache', E('2-54962-A', hp=190, trem=[6.5, .38], fo=.6), v=.42, var=.05, l=2.3, fo=.7)
s('sursaute', E('5-234335-A', de=.27, a=.70, hp=200, r=1.14), E('4-176914-A', a=.62, hp=200, r=1.06), v=.6, var=.05, l=.5)
s('coeur_vite', M(*[Z('coeur_b', 3 + i % 5, l=.6, f=(62 + i % 2, 48), ecart=.165, chair=2.6, _t=.46 * i, g=(0, -1, -.4, -1.4)[i % 4]) for i in range(20)]), tour=9.2, boucle=1, v=.6)
# ── il l'a vue : pas de musique, pas de grincement. La pièce est coupée, un souffle se bloque, puis un seul coup très grave qu'on sent plus qu'on ne l'entend ; ses pas partent ensuite
s('simon_voit', *[M(E('5-234335-A', de=.27, a=.64, hp=180, lp=3600, r=.84, env=[[0, 0], [.03, 1], [.30, .9], [.36, 0]], g=1), K(RP + 'cloth3', r=.8, t=.05, lp=2400, g=-13), Z('coup_corps', 5 + i, l=.95, f=(64 - 3 * i, 28), d=.17, _t=.40, g=6)) for i in range(2)], v=.85, var=.03, l=1.5, hp=24, fo=.12)
# ── il arme son geste : le cuir et le manteau qui se tendent, un souffle court par le nez, la masse de la hache qui quitte le sol. Rien qui grince
s('simon_leve', *[M(K(RP + 'cloth%d' % (2 + i), r=.62, hp=70, g=-3), K(RP + 'handleSmallLeather' + ('2' if i else ''), r=.58, t=.10, g=-5), K(I + 'impactSoft_heavy_00%d' % i, r=.5, lp=600, t=.02, fo=.1, g=-15), Z('souffle_v', 90 + i, l=.6, temps=((.0, .5, 'in'),), taille=1.35, _t=.16, _lp=1900, _hp=140, g=-8), Z('whoosh', 95 + i, l=.7, f=(90, 260, 120), larg=.7, pic=.6, corps=1.6, sifflet=0., _t=.10, g=-5)) for i in range(2)], v=.7, var=.05, l=1.1, fo=.2)
# ── son sursaut à lui : le même choc que sursaut_1 sans les violons ni le cri. Du bois, du fer, de l'air, une salle qui répond
s('simon_choc', M(Z('boum', 43, l=1.7, f=(150, 34), chute=.55, clac=1., sale=.8, g=3), K(SF + 'explosion_01', r=.7, pic=.008, g=3), K(W + 'metal_slam_01', r=.6, hp=180, pic=.006, g=8), K(I + 'impactPunch_heavy_002', r=.7, pic=.004, g=5), K(I + 'impactWood_heavy_002', r=.7, hp=160, pic=.006, g=9), sat=1.6, salle=[1.3, .16, .45]), v=1, plein=1, gf=5, l=1.8, fo=.7)
# ── les sursauts : tout est dans la première milliseconde ; quatre familles qu'on ne confond pas
s('sursaut_1', M(Z('archets', 5, l=1.9, f=392, notes=(0, 1, 6, 7, 13), att=.003, chute=.9, g=3), Z('archets', 6, l=1.5, f=784, notes=(0, 1, 5), att=.003, chute=.6, g=-2), Z('boum', 43, l=1.7, f=(150, 36), chute=.6, clac=1., sale=.8, g=2), K(CR + 'scream_01', r=.7, etire=1.4, g=-5), K(SF + 'explosion_01', r=.7, pic=.008, g=-4), K(W + 'metal_slam_01', r=.6, pic=.008, g=-5), sat=1.8, salle=[1.5, .2, .5]), v=1, plein=1, gf=5, l=2.1, fo=.8)
s('sursaut_2', M(K(W + 'metal_slam_01', r=.52, pic=.006, g=3), K(W + 'metal_sheet_05', r=.6, pic=.008, g=1), K(BR + 'metal_hit_02', r=.55, pic=.006, g=1), Z('lame_nue', 31, l=1.9, f=587, d=.85, g=1), Z('lame_nue', 32, l=1.9, f=622, d=.8, g=0), Z('boum', 46, l=1.5, f=(170, 40), chute=.5, clac=1., sale=.9, g=3), E('5-173568-A', a=1.3, r=.72, hp=500, t=.02, g=-3), K(IF + 'scratch_005', r=.5, etire=1.6, t=.03, g=-5), sat=2., salle=[1.7, .22, .7]), v=1, plein=1, gf=5, l=2.1, fo=.8)
s('sursaut_3', M(Z('cuivre', 7, l=2.1, f=55, notes=(0, 6, 7, 13), att=.004, tenue=.45, chute=1., clair=3600, g=4), Z('cuivre', 8, l=1.8, f=110, notes=(0, 1), att=.004, tenue=.3, chute=.8, clair=4200, g=0), Z('boum', 45, l=2., f=(130, 32), chute=.9, clac=1., sale=.7, queue=.8, g=3), K(SK + 'lowFrequency_explosion_000', r=.75, pic=.004, g=-1), K(R1 + 'gong_02', r=.42, pic=.006, g=-6), K(R1 + 'slam_02', r=.6, pic=.003, g=2), K(I + 'impactPlate_heavy_001', r=.6, pic=.003, g=-1), sat=1.7, salle=[1.8, .2, .35]), v=1, plein=1, gf=5, l=2.15, fo=.8)
s('sursaut_4', M(M(Z('boum', 47, l=1.3, f=(180, 38), chute=.45, clac=1.2, sale=1., g=5), K(I + 'impactPunch_heavy_002', r=.6, pic=.004, g=2), K(SK + 'explosionCrunch_001', r=.7, pic=.006, g=0), K(I + 'impactPlate_heavy_002', r=.62, pic=.004, g=0), Z('archets', 27, l=1.2, f=523, notes=(0, 1, 2, 6), att=.003, chute=.4, g=-2), K(R1 + 'slam_03', r=.62, pic=.005, g=1), g=5), M(E('2-54961-A', a=1.5, inv=1, r=1.25, hp=250, env=[[0, 0], [.5, .25], [1.15, 1], [1.165, 0], [3, 0]], g=2), Z('montee', 9, l=1.165, f=(180, 900), notes=(0, 1, 6), bruit_=1., puiss=3.2, g=-3), t=.42, g=-1), sat=1.8, salle=[1.1, .1, .45]), v=1, plein=1, gf=4, l=2., fo=.3)  # l'ordre surprend : le choc d'abord, puis un souffle à l'envers qui aspire tout et se coupe net
s('aspire', M(E('2-54961-A', a=1.0, inv=1, r=1.25, hp=250, env=[[0, 0], [.4, .3], [.79, 1], [.8, 0], [2, 0]], g=2), Z('montee', 9, l=.8, f=(180, 900), notes=(0, 1, 6), bruit_=1., puiss=3.2, g=-2)), v=.8, l=.8, fo=.01)  # le même souffle, seul : se lance avant n'importe quel sursaut, qui tombe à sa fin
# ── la maison se referme : chaînes, pince, cadenas, rideaux
def maille(n, r_, t, g): return K(RB + 'chain_0%d' % n, r=r_, t=t, g=g)
s('chaine_tire', M(maille(1, .72, 0, 0), maille(3, .66, .18, 0), maille(2, .78, .42, -1), AD('inventory/chainmail2', r=.6, t=.1, g=-6), K(I + 'impactMetal_medium_001', r=.62, t=.62, g=-2), bois('heavy', 1, r=.7, t=.62, fo=.08, g=-4), K(RP + 'metalLatch', r=.7, t=.70, g=-6), salle=[.6, .15, .5]), M(maille(3, .7, 0, 0), maille(1, .8, .3, -1), AD('inventory/chainmail1', r=.62, t=.05, g=-6), K(I + 'impactMetal_medium_003', r=.6, t=.5, g=-2), bois('heavy', 3, r=.68, t=.5, fo=.08, g=-4), K(RP + 'metalLatch', r=.75, t=.6, g=-7), salle=[.6, .15, .5]), v=.8, var=.05)
s('chaine_tombe', M(maille(2, .62, 0, -2), K(I + 'impactMetal_heavy_001', r=.6, t=.30, g=0), bois('heavy', 2, r=.6, t=.30, fo=.08, g=1), Z('boum', 160, l=.5, f=(120, 50), chute=.14, clac=.5, _t=.30, g=0), maille(3, .6, .32, 1), maille(1, .7, .46, 0), K(I + 'impactMetal_medium_002', r=.75, t=.52, g=-5), maille(2, .8, .74, -5), AD('inventory/metal-ringing', r=.6, t=.34, g=-10), K(W + 'metal_falling_01', r=.7, t=.6, g=-9), salle=[.7, .18, .5]), v=.95, pic=.3)
s('pince_coupe', *[M(Z('racle', 80 + i, l=.42, planche=9, aigu=.9, modes=((880, 30), (1960, 36), (3120, 40), (4900, 40)), e=((0, 0), (.3, .4), (.95, 1), (1, 0)), g=-9), K(RP + 'metalClick', r=.5, a=.14, t=.34, g=0), K(RB + 'metal_0%d' % (1 + i), r=.7, pic=.44, g=0), K(I + 'impactMetal_light_00%d' % (1 + 2 * i), r=.8, t=.43, g=1), Z('sec', 5 + i, fs=(2100, 3370, 5200), ds=(.03, .022, .014), gs=(1, .8, .5), clic=1.2, l=.2, _t=.435, g=2), maille(2, 1.05, .47, -8), K(RP + 'metalLatch', r=.6, t=.52, g=-7), salle=[.4, .12, .6]) for i in range(2)], v=.85, var=.05, pic=.43)
s('cadenas_choc', M(K(I + 'impactMetal_medium_000', r=.85, g=0), K(I + 'impactPlate_light_002', r=.9, g=-4), maille(2, .95, .03, -7), K(RP + 'metalLatch', r=.85, t=.05, g=-5), K(I + 'impactMetal_light_002', r=.95, t=.16, g=-7), K(I + 'impactMetal_light_004', r=1., t=.27, g=-11), bois('medium', 0, r=.8, t=.01, fo=.08, g=-7), salle=[.45, .12, .6]), M(K(I + 'impactMetal_medium_004', r=.8, g=0), maille(3, 1., .02, -7), K(RP + 'metalLatch', r=.8, t=.04, g=-5), K(I + 'impactMetal_light_001', r=.9, t=.14, g=-7), bois('medium', 2, r=.8, t=.01, fo=.08, g=-7), salle=[.45, .12, .6]), v=.8, var=.06)
s('rideau_tire', *[M(Z('frottement', 90 + i, l=.72, f=(420, 1250, 620), larg=1.1, e=((0, 0), (.12, .8), (.75, 1), (1, 0)), g=0), *[K(RP + 'metalClick', r=1.15 + .07 * (k % 3), a=.14, t=.02 + .55 * (k / 11) ** (.8 + .15 * i), g=-9 - (k % 4) * 1.5) for k in range(12)], K(RP + 'cloth%d' % (1 + i), r=.7, t=.05, g=0), K(RP + 'cloth%d' % (3 + i), r=.62, t=.5, g=-3), AD('inventory/cloth-heavy', r=.7, t=.55, g=-6)) for i in range(2)], v=.65, var=.06)
s('fourchette', M(K(I + 'impactGlass_light_001', r=1.25, g=-4), K(I + 'impactMetal_light_003', r=1.7, g=-3), Z('sec', 21, fs=(2630, 5480, 8900), ds=(.16, .09, .05), gs=(1, .6, .3), clic=.7, l=.6, g=0), K(I + 'impactMetal_light_001', r=1.8, t=.15, g=-9), K(R1 + 'dishes_03', r=1.2, a=.2, t=.02, g=-12)), M(Z('racle', 84, l=.38, planche=9, aigu=1., modes=((2300, 40), (3650, 44), (5400, 44)), g=-6), Z('sec', 22, fs=(2480, 5230, 8400), ds=(.15, .08, .05), gs=(1, .6, .3), clic=.6, l=.6, _t=.36, g=0), K(I + 'impactGlass_light_003', r=1.3, t=.36, g=-6)), v=.45, var=.08)
s('grille_pain_saute', M(K(R1 + 'spring_04', r=.95, g=2), K(MB + 'metal_spring_01', r=1.05, g=-2), K(R1 + 'metal_04', r=.9, g=0), K(RP + 'metalClick', r=.7, a=.14, g=0), K(I + 'impactTin_medium_002', r=.9, t=.015, g=-3), Z('boum', 161, l=.25, f=(160, 80), chute=.06, clac=.8, g=-4), K(I + 'impactTin_medium_000', r=1.1, t=.12, g=-11), Z('sec', 23, fs=(1730, 2890, 4410), ds=(.2, .15, .09), gs=(1, .7, .5), clic=.2, l=.6, _t=.01, g=-9), sat=1.3), v=.9, plein=1, l=.9)
# ── le téléphone fixe et la télé : tout passe par un petit haut-parleur
FIL = dict(hp=430, lp=2700, sat=1.6)
@son
def ligne(r, l=13., craque=5.):  # le souffle d'une vieille ligne : bande étroite, secteur très loin, petits craquements
    n = int(l * SR); t = TT(l); o = norme_e(passe(bruit(r, n, -1.5), 380, 3000)) * (1 + .18 * lent(r, n, .7)) + .10 * np.sin(2 * np.pi * 150 * t) + .16 * np.sin(2 * np.pi * 350 * t + .4 * lent(r, n, .3))
    for q in r.uniform(0, l - .05, int(l * craque)): ajoute(o, q, passe(r.standard_normal(400), 700, 3400) * np.exp(-np.arange(400) / r.uniform(20, 90)), r.uniform(.6, 3.2))
    return o
s('horloge_combine', M(M(*[E('4-188033-A', de=.95, a=1.6, t=i, r=.96 if i % 2 else .84, g=0 if i % 2 else -2) for i in range(12)], salle=[1.1, .5, .3], **FIL, g=0), Z('ligne', 8, l=13, _env=fond(12), g=-19)), tour=12, boucle=1, v=.55)
s('souffle_combine', M(*[x for t, r_, g in ((.2, .9, 0), (5.1, .86, -1)) for x in (HO(0, 1.04, r=r_, t=t, g=g - 4, fi=.1, fo=.2, **FIL), HO(1.24, 2.95, r=r_, t=t + 1.45, g=g, fi=.04, fo=.5, **FIL))], Z('ligne', 9, l=10.8, craque=3., _env=fond(9.8), g=-17)), tour=9.8, boucle=1, v=.6)
@son
def neige_s(r, l=10.5):  # plus de programme : le souffle de l'écran, le secteur, des grains qui claquent
    n = int(l * SR); t = TT(l); o = norme_e(masque(r.standard_normal(n), lambda q, h: (.25 + 1 / (1 + (h / 2300) ** 2)) * (1 + .12 * np.sin(np.log(h + 60) * 3 + 2 * np.sin(q * 9))))) * (1 + .12 * lent(r, n, 5.)); b = scie(np.full(n, 50.)); o = passe(o + .35 * norme_e(passe(b, 90, 1400)) * (1 + .3 * lent(r, n, 1.2)), 210, 6800)
    for q in r.uniform(0, l - .05, int(l * 9)): ajoute(o, q, passe(r.standard_normal(300), 1200, 8000) * np.exp(-np.arange(300) / 30), r.uniform(.8, 2.4))
    return sature(norme_e(o), 1.1)
s('tele_neige', Z('neige_s', 5), boucle=1, v=.65, l=8)
def petit_poste(o, r, lo=260, hi=4300, sale=.03): o = passe(o, lo, hi, 2); o = Y.cloches_eq(o, (900, 1.1, 4), (2300, 1.6, 3)); return sature(norme_e(o) * .8, 1.7) + sale * norme_e(passe(r.standard_normal(len(o)), 500, 6000))
def xylo(f, d=.35): return modes(np.random.default_rng(int(f)), d, [f, f * 3.93, f * 9.2], [d * .42, d * .16, d * .05], [1, .35, .15], .001)
@son
def generique_s(r, bpm=138.):  # générique d'un vieux dessin animé, écrit pour le jeu : pompe de fanfare, xylophone, sifflet à coulisse ; huit mesures, la boucle tombe juste
    b = 60 / bpm; n = int(round(32 * b * SR)); o = np.zeros(n + SR)
    A = [(0, 0), (.5, 4), (1, 7), (2, 9), (2.5, 7), (3, 4)], [(0, 5), (.5, 9), (1, 12), (2, 11), (2.5, 9), (3, 7)], [(0, 0), (.5, 4), (1, 7), (2, 10), (2.5, 9), (3, 6)], [(0, 7), (.5, 6), (1, 7), (1.5, 9), (2, 11), (3, -5), (3.5, -1)], [(0, 0), (.5, 4), (1, 7), (1.5, 7), (2, 9), (2.5, 7), (3, 12)], [(0, 14), (.5, 12), (1, 9), (2, 5), (2.5, 9), (3, 12)], [(0, 7), (.5, 4), (1, 0), (1.5, 4), (2, 2), (2.5, 6), (3, 9), (3.5, 11)], [(0, 12), (1, 7), (1.5, 7), (2, 12)]
    acc = (0, 5, 0, 7, 0, 5, 7, 0)
    for m, (L_, c) in enumerate(zip(A, acc)):
        for q, k in L_:
            sw = q + (.09 if q % 1 else 0); f = 523.25 * 2 ** (k / 12); ajoute(o, (m * 4 + sw) * b, xylo(f * 2), .75)
            if m >= 4: d = .3; t = TT(d); ajoute(o, (m * 4 + sw) * b, np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * 5.5 * t)) * np.minimum(1, t / .02) * np.exp(-t / .16) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t / .1), .5)  # la clarinette double à la reprise
        for q in range(4):
            i = (m * 4 + q) * b
            if q % 2 == 0: d = .26; t = TT(d); f = 65.4 * 2 ** ((c + (0 if q == 0 else -5)) / 12) * 2; ajoute(o, i, (np.sin(2 * np.pi * f * t) + .6 * np.sin(4 * np.pi * f * t) + .35 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / .012) * np.exp(-t / .13), .8); ajoute(o, i, passe(r.standard_normal(1600), 60, 500) * np.exp(-np.arange(1600) / 300), .8)
            else:
                d = .13; t = TT(d); e = np.minimum(1, t / .01) * np.minimum(1, (d - t) / .03)
                for k in (0, 4, 7): f = 261.6 * 2 ** ((c + k) / 12); ajoute(o, i, passe(scie(np.full(len(t), f)) + scie(np.full(len(t), f * 1.006)), 200, 3000) * e, .22)
                ajoute(o, i, passe(r.standard_normal(3800), 900, 6500) * np.exp(-np.arange(3800) / 700), .32)
    d = .42; t = TT(d); ajoute(o, 31 * b, np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .3, d], [560, 1750, 1500])) / SR + .5 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .05), .55)
    o[:SR] += o[n:n + SR]; o = o[:n]; x = np.arange(n); w = 26 * np.sin(2 * np.pi * 4 * x / n) + 9 * np.sin(2 * np.pi * 17 * x / n); o = np.interp((x + w) % n, x, o); z = np.concatenate([o, o, o]); return petit_poste(z, r)[n:2 * n]  # la bande pleure un peu, sans casser la boucle
s('tele_dessin', Z('generique_s', 3), tour=32 * 60 / 138, fixe=1, boucle=1, v=.7)
@son
def jingle_s(r, l=3.1):  # le journal du soir, écrit pour le jeu : téléscripteur, trois appels de cuivres, une timbale, un accord qui tient
    o = np.zeros(int(l * SR)); f0 = 146.8
    for q in np.arange(0, 2.2, .083): ajoute(o, q + r.uniform(-.006, .006), sec(r, (1900, 3100, 4700), (.012, .009, .006), (1, .8, .6), 1.2, .05), .28)
    for q, c, d, g in ((.04, (0, 7, 12), .13, .8), (.25, (0, 7, 12), .13, .8), (.46, (5, 12, 17), .3, .9), (.88, (3, 10, 15, 19), .3, .95), (1.30, (0, 7, 12, 16, 19, 24), 1.7, 1.15)): ajoute(o, q, norme(Y.fait('cuivre', int(q * 100), l=min(l - q, d * 1.5 + .25), f=f0, notes=c, att=.018, tenue=d * .7, chute=.1 + d * .45, clair=3800, chute_ton=0)), g)
    for q, g in ((.46, .6), (.88, .7), (1.06, .35), (1.13, .4), (1.2, .5), (1.30, 1.)): ajoute(o, q, boum(r, .8, (118, 98), .35, .3, .2, .2), g * .55)
    ajoute(o, 1.3, passe(r.standard_normal(int(1.5 * SR)), 3000, 9000) * np.exp(-TT(1.5) / .4), .12); return petit_poste(o, r, 190, 5200, .015)
s('tele_infos', Z('jingle_s', 2), v=.55, l=3.05, fo=.5)
# ── le courant : il s'en va d'un coup, avec tout ce qui ronronnait
s('courant_saute', M(K(R1 + 'switch_02', r=.42, pic=.006, g=3), bois('heavy', 0, r=.7, pic=.01, fo=.08, g=-1), Z('boum', 162, l=.8, f=(140, 42), chute=.24, clac=1., queue=.5, g=2), Z('arc', 36, l=.45, dens=90, chute=.18, _hp=400, g=-2), Z('energie', 24, l=1.9, f=(34, 200), sens=-1, clair=2600, _t=.03, g=0), Z('frigo_fin', 6, l=1.5, _t=.12, g=-7), K(R1 + 'metal_10', r=.62, t=.02, g=-7), sat=1.5, salle=[1., .18, .4]), v=.95, plein=1, l=2.6, fo=.8)
# ── la vieille voiture : le démarreur peine, tousse, puis elle part
@son
def demarreur(r, l=1.6, f=(5.4, 4.2), dents=26, force_=1.):  # démarreur fatigué : chaque compression freine le moteur, les dents chantent
    n = int(l * SR); v = np.interp(np.linspace(0, 1, n), [0, .06, .5, 1], [f[0] * .4, f[0], (f[0] + f[1]) / 2, f[1]]); p = np.cumsum(v) / SR; c = .5 - .5 * np.cos(2 * np.pi * p); w = 1 - .42 * c ** 2; g = np.cumsum(v * w) / SR; e = .25 + .75 * (1 - c) ** 1.3
    o = norme_e(passe(scie(np.gradient(g) * SR * dents * 2.05), 160, 3400)) * e * .7 + .5 * norme_e(passe(scie(np.gradient(g) * SR * dents), 90, 1200)) * e + .5 * norme_e(masque(bruit(r, n, -2), bande(900, .9))) * e; k = np.diff(np.floor(p), prepend=0) > 0
    for i in np.nonzero(k)[0]: ajoute(o, i / SR, boum(r, .22, (120, 62), .05, .6, .8, .3), 2.2 * force_)
    a = np.minimum(1, np.arange(n) / (.02 * SR)) * np.minimum(1, (n - np.arange(n)) / (.05 * SR)); return sature(norme_e(o) * a, 1.6)
@son
def rates(r, l=1., t_=((0, 1.), (.13, .7), (.3, .5)), f=(96, 48)):  # des ratés dans l'échappement
    o = np.zeros(int(l * SR))
    for q, g in t_: ajoute(o, q, boum(r, .3, f, .07, .7, 1.2, .6), g); ajoute(o, q, passe(bruit(r, int(.12 * SR), -1), 200, 2600) * np.exp(-TT(.12) / .03), .5 * g)
    return o
s('moteur_tousse', M(K(RP + 'metalClick', r=.8, a=.14, g=-9), Z('demarreur', 3, l=1.55, _t=.12, g=0), Z('rates', 4, l=.9, t_=((0, 1.), (.17, .6), (.27, .8), (.55, .35)), _t=1.5, g=0), E('4-201988-A', a=.5, r=.7, lp=1600, t=1.48, env=[[0, 1], [.2, .6], [.6, 0]], g=-4), sat=1.3), M(K(RP + 'metalClick', r=.75, a=.14, g=-9), Z('demarreur', 6, l=2.1, f=(5., 2.9), _t=.12, g=0), Z('rates', 8, l=.7, t_=((0, .8), (.21, .5)), _t=2.15, g=-3), sat=1.3), v=.8, var=.03, echo=.1)
s('moteur_part', M(K(RP + 'metalClick', r=.8, a=.14, g=-9), Z('demarreur', 9, l=1.0, f=(5.2, 5.6), _t=.1, g=-1), Z('rates', 11, l=1.3, t_=tuple((q, .6 + .08 * i) for i, q in enumerate((0, .16, .29, .39, .48, .55, .62, .68, .74))), _t=.95, g=0), E('4-201988-A', de=3.55, a=5., r=1.08, lp=3600, t=1.2, fi=.15, fo=.5, g=4), E('4-186936-A', a=2.4, r=1.0, lp=3200, t=2.15, fi=.6, fo=.7, g=0), E('1-62565-A', a=2.6, r=1.12, lp=1200, t=1.6, fi=.5, fo=.7, g=-3), sat=1.4), v=.9, l=4.5, fo=.6, echo=.1)
s('moteur_vieux', M(E('4-186936-A', tapis=15, lp=3400, vie=[.5, 1.5], g=0), E('1-62565-A', tapis=15, r=.92, lp=900, vie=[.3, 2], g=-1), Z('rates', 13, l=15, t_=tuple((q, g) for q, g in ((1.9, .7), (4.35, .5), (4.6, .8), (8.2, .6), (11.1, .8), (11.32, .45))), _lp=900, g=-21), Z('vitre_tremble', 5, l=15, f=13., fs=(420, 760, 1310, 2050), e=((0, .6), (.3, .9), (.6, .5), (1, .6)), g=-15)), boucle=1, v=.65, l=12)
s('pare_brise', M(K(I + 'impactGlass_heavy_003', r=.62, pic=.006, g=2), K(BR + 'glass_breaking_06', r=.72, pic=.008, g=2), QB(35, r=.7, pic=.006, g=0), Z('boum', 163, l=.9, f=(150, 44), chute=.3, clac=1., queue=.6, g=2), K(I + 'impactPlate_heavy_001', r=.7, pic=.008, g=-1), Z('lame_nue', 41, l=1., f=980, d=.3, _t=.004, g=-6), K(BR + 'glass_breaking_04', r=.85, t=.07, g=-2), K(BR + 'glass_falling_02', r=.9, t=.22, g=-5), K(BR + 'glass_falling_04', r=1., t=.55, g=-9), Z('manche', 14, l=.9, f=17., _t=.05, g=-9), K(BR + 'glass_falling_01', r=1.1, t=.95, g=-14), sat=1.6, salle=[.4, .14, .6]), v=1, plein=1, gf=2, l=2.2, fo=.7)
s('bache', M(Z('frottement', 95, l=2.1, f=(300, 1500, 700, 380), larg=1.3, e=((0, 0), (.1, .9), (.7, 1), (.9, .4), (1, 0)), rugueux=.9, g=0), *[K(R1 + 'paper_0%d' % k, r=q, t=u, g=g) for k, q, u, g in ((1, .5, .05, 0), (2, .46, .5, -1), (3, .52, 1.0, 0), (1, .44, 1.45, -3))], AD('inventory/cloth-heavy', r=.55, t=.1, g=-2), K(RP + 'cloth4', r=.5, t=.8, g=-3), Z('whoosh', 96, l=.9, f=(160, 520, 140), pic=.5, corps=1.4, battement=1, _t=1.35, g=-3), K(I + 'impactSoft_heavy_002', r=.7, lp=900, t=2.05, g=-4), AD('inventory/cloth', r=.6, t=2.1, g=-6)), v=.7, echo=.1)
s('portiere_vieille', M(K(RP + 'metalLatch', r=.6, g=-3), E('5-177779-A', de=.2, a=1.3, r=.86, hp=220, t=.06, g=-3, fo=.15), E('4-107120-A', a=.9, r=.9, hp=220, t=.2, g=-8, fo=.2), K(R1 + 'slam_05', r=.62, pic=1.32, g=2), K(R1 + 'slam_06', r=.7, pic=1.325, g=0), Z('boum', 164, l=.5, f=(115, 52), chute=.12, clac=.4, _t=1.31, g=0), K(I + 'impactTin_medium_001', r=.62, t=1.33, g=-5), K(RP + 'metalLatch', r=.7, t=1.36, g=-6), Z('vitre_tremble', 7, l=.5, f=27., fs=(420, 760, 1310, 2050), e=((0, 1), (.4, .4), (1, 0)), _t=1.34, g=-12)), v=.85, pic=1.31)
s('clefs_prises', M(K(RP + 'metalClick', r=1.05, a=.14, g=-7), K(MB + 'keys_01', g=0), K(MB + 'keys_04', r=.95, t=.22, g=-2), AD('inventory/metal-small2', r=1.1, t=.03, g=-9), K(RP + 'cloth1', r=.9, t=.42, g=-10)), v=.6, var=.04)
s('bois_craque', M(E('5-188606-A', de=.0, a=1.1, r=.72, hp=70, lp=3800, g=0), K(W + 'wood_cracking_02', r=.7, t=.42, g=-7), salle=[.8, .25, .3]), M(K(RP + 'creak2', r=.62, g=0), K(W + 'wood_cracking_01', r=.6, t=.3, g=-5), Z('pese', 5, l=1., f=58, g=-6), salle=[.8, .25, .3]), M(K(W + 'wood_cracking_03', r=.56, g=0), bois('light', 2, r=.6, t=.11, fo=.08, g=-5), Z('pese', 6, l=.8, f=66, _t=.05, g=-6), salle=[.8, .25, .3]), M(K(RP + 'creak1', r=.55, g=0), K(W + 'wood_squeak_02', r=.5, t=.5, g=-6), Z('pese', 7, l=1.2, f=52, g=-5), salle=[.8, .25, .3]), v=.55, var=.08, echo=.25)
s('plafond_pas', *[M(M(bois('heavy', i, r=.52, fo=.08, pic=.012, g=2), K(I + 'footstep_wood_00%d' % i, r=.5, pic=.012, g=0), Z('boum', 170 + i, l=.6, f=(92 - 3 * i, 44), chute=.2, clac=.3, queue=.8, g=3), bois('medium', i, r=.5, t=.16 + .02 * i, fo=.08, g=-5), lp=800, eq=[(120, .8, -5), (310, .9, 10), (560, 1., 9)], g=0), K(W + 'wood_squeak_0%d' % (1 + i % 2), r=.45 + .04 * i, lp=1500, t=.14, g=-13), Z('gravier', 175 + i, l=.5, dens=60, e=((0, 0), (.1, 1), (1, 0)), grave=.1, _hp=1800, _t=.05, g=-24), K(I + 'impactGlass_light_00%d' % i, r=.7, t=.03, g=-22), salle=[.6, .25, .2]) for i in range(4)], v=.85, var=.05, l=.95)
# ── ce qui monte, ce qui reste dessous
s('tension_monte', M(Z('montee', 14, l=12., f=(49, 196), notes=(0, 1, 6, 7), bruit_=.35, trem=.25, clair=3000, puiss=2.4, g=0), Z('archets', 24, l=12., f=233, notes=(0, 1, 2), att=9., chute=8., glisse=5., frotte=.8, clair=5200, g=-7), Z('montee', 15, l=5., f=(196, 988), notes=(0, 1, 6, 13), bruit_=.8, puiss=2.6, _t=7., g=-3), *[Z('boum', 180 + i, l=.7, f=(82, 40), chute=.2, clac=.15, queue=.4, _t=q, g=-9 + i * .55) for i, q in enumerate((0, 1.5, 2.95, 4.3, 5.55, 6.7, 7.75, 8.7, 9.55, 10.3, 10.95, 11.45))], env=[[0, .35], [11.96, 1], [11.99, 0], [13, 0]]), large=1, st=1, v=.75, l=12., fo=.01, kb=64)
s('drone_bas', M(Z('presence_s', 6, l=22.5, f=33.), Z('bourdon', 41, l=22.5, f=36.7, notes=(0, 7, 13), clair=300, air=.2, g=-3), Z('vent_siffle', 42, l=22.5, lo=150, hi=380, vie=.2, g=-10), Z('piece', 43, l=22.5, f=52, clair=240, g=-6)), large=1, st=1, boucle=1, v=.45, l=20, kb=64)
# ── l'intro : la forêt rouge. Pas un insecte, pas un oiseau : du vent, du bois sec, et quelque chose de très grand
LOIN = dict(lp=2400, salle=[2.4, .72, .35])
s('foret_rouge', M(E('2-104952-B', tapis=22.5, r=.82, lp=1500, vie=[.3, 5], g=0), E('5-157204-B', tapis=22.5, r=.7, lp=900, vie=[.25, 5], g=-4), Z('vent_siffle', 52, l=22.5, lo=190, hi=480, vie=.3, g=-6), Z('bourdon', 53, l=22.5, f=41.2, notes=(0, 6, 13), clair=260, air=.25, g=-6), K(W + 'wood_cracking_02', r=.6, t=4.1, g=-9, **LOIN), K(BR + 'wood_breaking_04', r=.55, t=11.6, g=-12, **LOIN), E('5-188606-A', a=1.2, r=.5, t=16.2, g=-13, lp=1400, salle=[2.6, .8, .3]), TW('leaves01', r=.7, t=8.3, g=-15), TW('leaves02', r=.65, t=8.9, g=-17)), large=1, st=1, boucle=1, v=.5, l=20, kb=72)
s('ombre_murmure', M(Z('chuchotis', 54, l=13.5, n=3, inv=1, dist=.35, taille=1.1, debit=3.4, _vie=[.5, 6], g=-1), Z('chuchotis', 55, l=13.5, n=1, inv=1, dist=.08, taille=1.35, grave=.35, debit=2.4, _vie=[.35, 7], g=0), Z('souffle_v', 56, l=13.5, temps=((.3, 4., 'in'), (4.8, 5.2, 'out'), (10.4, 2.8, 'in')), taille=1.7, rale=.2, trembl=.3, g=-11)), boucle=1, v=.75, l=11, echo=.4)
s('ombre_glisse', *[M(Z('whoosh', 71 + i, l=1.15 + .1 * i, f=(190, 720 + 90 * i, 170), pic=.55, larg=.8, corps=1.5, g=0), Z('chuchotis', 23 + i, l=1.2, n=3, inv=1, taille=1.3, g=-4), K(CR + 'breath', inv=1, r=.58 + .05 * i, t=.15, g=-6), Z('frottement', 97 + i, l=1., f=(260, 800, 300), larg=1.2, _t=.1, g=-9), TW('leaves0%d' % (1 + i % 2), r=.75, t=.35, g=-12)) for i in range(3)], v=.65, var=.08, echo=.4)
s('ombre_cri', M(Z('cri', 35, l=1.5, f=((0, 240), (.08, 760), (.5, 680), (1, 210)), v=('eu', 'i'), taille=1.35, rauque=.95, sous=.6, souffle=1.1, gorge=.7, att=.012, g=0), K(CR + 'scream_02', r=.62, etire=1.25, g=-1), Z('chuchotis', 36, l=1.5, n=5, inv=1, taille=1.2, g=-6), Z('archets', 28, l=1.4, f=587, notes=(0, 1, 2), att=.01, chute=.8, glisse=-3., g=-7), sat=1.9, salle=[1.8, .25, .5]), M(Z('cri', 37, l=1.4, f=((0, 420), (.1, 980), (.4, 700), (1, 160)), v=('i', 'a'), taille=1.25, rauque=.95, sous=.5, souffle=1.2, gorge=.6, att=.012, g=0), K(CR + 'scream_01', r=.58, etire=1.2, g=-1), Z('chuchotis', 38, l=1.4, n=5, inv=1, taille=1.3, g=-6), K(C2 + 'monster_17', r=.7, g=-5), sat=1.9, salle=[1.8, .25, .5]), v=.95, plein=1, gf=3, l=2.1, fo=.8)
s('arbre_tombe', M(K(W + 'wood_cracking_04', r=.5, t=0, g=-2), K(W + 'wood_cracking_02', r=.46, t=.35, g=-1), K(BR + 'wood_breaking_03', r=.5, t=.72, g=0), E('5-188606-A', a=1., r=.36, t=.5, hp=50, lp=1800, g=-2), K(W + 'wood_breaking_01', r=.45, t=1.25, g=1), Z('whoosh', 57, l=1.5, f=(110, 420, 760), pic=.85, larg=1.1, corps=1.8, _t=1.0, g=-4), *[TW('leaves0%d' % (1 + k % 2), r=.8 - .04 * k, t=1.3 + .17 * k, g=-9 + k) for k in range(6)], M(Z('boum', 165, l=2.2, f=(96, 28), chute=.9, clac=.9, queue=.9, g=4), K(W + 'wood_breaking_02', r=.45, pic=.008, g=1), bois('heavy', 3, r=.45, pic=.01, fo=.08, g=1), K(C2 + 'stomp_01', r=.7, pic=.01, g=0), t=2.35, g=9), K(BR + 'wood_falling_01', r=.6, t=2.5, g=-3), K(BR + 'falling_04', r=.6, t=2.75, g=-5), TW('leaves01', r=.6, t=2.45, g=-4), TW('leaves02', r=.55, t=2.8, g=-8), K(W + 'wood_falling_05', r=.6, t=3.2, g=-12), sat=1.4, salle=[1.8, .2, .3]), v=1, plein=1, l=4.8, fo=1.3, pic=2.35)
# ── Yiero : vingt-cinq mètres. Tout ce qu'il fait arrive en retard et par le sol
s('yiero_souffle', M(*[x for t, r_, g in ((.2, .42, 0), (9., .39, -1)) for x in (HO(0, 1.04, r=r_, t=t, g=g - 4, lp=640, eq=[(380, 1., 6)], fi=.3, fo=.4, salle=[3., .4, .2]), HO(1.24, 3., r=r_ * .95, t=t + 3.1, g=g, lp=600, eq=[(340, 1., 6)], fi=.15, fo=.9, salle=[3., .4, .2]), Z('souffle_v', 58, l=5., temps=((.1, 4.6, 'out'),), taille=2.4, rale=.7, trembl=.1, _t=t + 3.1, _lp=700, g=g - 6))], Z('bourdon', 59, l=19, f=30.9, notes=(0, 7, 13), clair=170, air=.1, _env=fond(18), g=-13), Z('gronde_sol', 60, l=19, f=34, cailloux=.2, _env=fond(18), _lp=300, g=-17)), tour=18, boucle=1, v=.7, hp=24)
s('yiero_tourne', M(K(W + 'wood_breaking_01', r=.3, t=.1, g=0), E('5-188606-A', a=1.2, r=.26, hp=40, lp=1500, t=.3, g=2), K(BR + 'rock_breaking_02', r=.4, t=.9, g=-1), K(W + 'wood_cracking_04', r=.32, t=1.5, g=0), K(W + 'wood_cracking_02', r=.28, t=2.0, g=0), K(RP + 'creak2', r=.3, t=1.7, g=0), K(W + 'wood_breaking_02', r=.28, t=2.9, g=1), Z('gronde_sol', 61, l=5.4, f=38, cailloux=.6, _env=[[0, 0], [.8, 1], [4., .8], [5.4, 0]], g=0), Z('cuivre', 62, l=4.6, f=30.9, notes=(0, 6, 7), att=1.2, tenue=2.4, chute=1.4, clair=700, _t=.4, g=-1), K(C2 + 'monster_17', r=.4, etire=1.6, t=1.2, lp=900, g=-6), sat=1.4, salle=[3.4, .4, .25]), v=1, gf=2, l=6., fo=1.8, hp=26)
s('main_abat', M(Z('whoosh', 63, l=.5, f=(150, 620, 260), pic=.8, larg=.9, corps=1.6, g=1), M(Z('boum', 166, l=2., f=(110, 27), chute=.9, clac=1., sale=.8, queue=.9, g=5), K(C2 + 'stomp_01', r=.62, pic=.01, g=2), K(I + 'impactSoft_heavy_004', r=.5, pic=.008, g=1), K(BR + 'rock_breaking_01', r=.6, pic=.02, g=0), K(I + 'impactPlank_medium_002', r=.45, pic=.008, g=-2), t=.44, g=6), K(BR + 'rock_falling_03', r=.7, t=.6, g=-5), K(BR + 'rock_falling_08', r=.75, t=1.0, g=-9), Z('gravier', 64, l=1.4, dens=240, e=((0, 1), (.3, .6), (1, 0)), grave=.8, _t=.52, g=-10), sat=1.6, salle=[1.5, .2, .3]), v=1, plein=1, gf=2, l=2.6, fo=.9, pic=.44, hp=26)
s('main_agrippe', M(QB(8, r=.8, pic=.008, g=1), K(I + 'impactSoft_heavy_001', r=.75, pic=.01, g=1), K(RP + 'handleSmallLeather2', r=.62, t=.03, g=0), AD('inventory/cloth-heavy', r=.75, t=.02, g=0), K(RP + 'cloth4', r=.7, t=.16, g=-3), Z('frottement', 99, l=.5, f=(420, 1200, 500), larg=1., _t=.06, g=-3), K(W + 'wood_cracking_01', r=.55, t=.2, g=-9), Z('boum', 167, l=.4, f=(110, 52), chute=.1, clac=.4, g=-1), sat=1.4), v=.9, plein=1, l=1., fo=.3)
# ── l'école abandonnée
s('grille_rouillee', M(K(RP + 'metalLatch', r=.55, g=-3), E('5-177779-A', de=.1, a=2.2, r=.6, hp=120, t=.15, g=0, fi=.1, fo=.3), E('4-107120-A', a=1.8, r=.55, hp=120, t=.6, g=-3, fi=.2, fo=.3), maille(1, .7, .1, -12), Z('racle', 100, l=2.6, planche=.9, aigu=.3, modes=((310, 30), (690, 40), (1420, 44), (2280, 44)), e=((0, 0), (.1, .5), (.8, .8), (1, 0)), _t=.3, g=-10), K(I + 'impactMetal_heavy_002', r=.6, t=3.05, g=0), K(I + 'impactPlate_heavy_000', r=.55, t=3.06, g=-5), K(W + 'metal_spring_02', r=.5, t=3.1, g=-10), salle=[1.2, .2, .5]), v=.8, l=4.4, fo=.8, pic=3.05, echo=.2)
s('porte_ecole', M(K(RP + 'metalLatch', r=.5, g=0), K(I + 'impactMetal_medium_002', r=.55, t=.03, g=-3), K(W + 'metal_open_01', r=.7, t=.12, g=-2), E('5-187444-A', de=.4, a=2.1, r=.7, hp=80, t=.2, g=0, fi=.05, fo=.3), E('4-107120-A', a=1.2, r=.7, hp=200, t=.35, g=-9, fo=.2), K(R1 + 'slam_02', r=.55, t=2.25, g=-1), bois('heavy', 4, r=.55, t=2.26, fo=.08, g=0), Z('boum', 168, l=.9, f=(96, 38), chute=.3, clac=.3, queue=.6, _t=2.25, g=0), K(W + 'metal_sheet_03', r=.6, t=2.28, g=-10), salle=[2.4, .32, .4]), v=.85, l=4.6, fo=1.2, pic=2.25, echo=.35)
s('barre_porte', M(Z('racle', 101, l=.55, planche=9, aigu=.7, modes=((430, 26), (1010, 34), (1960, 40), (3300, 40)), e=((0, 0), (.2, .6), (.95, 1), (1, 0)), g=-5), M(K(I + 'impactMetal_heavy_000', r=.62, pic=.006, g=1), K(I + 'impactPlate_heavy_001', r=.6, pic=.008, g=0), bois('heavy', 0, r=.6, pic=.01, fo=.08, g=0), Z('boum', 169, l=.7, f=(110, 44), chute=.2, clac=.6, g=0), t=.55, g=4), K(I + 'impactMetal_medium_003', r=.7, t=.78, g=-6), K(RP + 'metalLatch', r=.6, t=.92, g=-7), salle=[1.9, .26, .45]), v=.95, l=2.8, fo=.9, pic=.55, echo=.3)
s('couloir_vide', M(Z('piece', 22, l=22.5, f=92, clair=430, prof=1.1, g=0), E('2-104952-A', tapis=22.5, r=.85, lp=1100, vie=[.32, 7], g=-5), Z('bourdon', 65, l=22.5, f=46.2, notes=(0, 7, 13), clair=240, air=.2, g=-9), K(R1 + 'door_close_03', r=.62, t=5.2, g=-10, lp=900, salle=[3., .85, .3]), K(R1 + 'spring_05', r=.6, t=12.6, g=-15, lp=1200, salle=[3., .85, .3]), K(I + 'impactMetal_light_002', r=.55, t=17.4, g=-15, lp=1500, salle=[3.2, .88, .3]), *[Z('sec', 66 + k, fs=(1180 + 90 * k, 2240, 3010), ds=(.02, .012, .008), gs=(1, .5, .3), clic=.2, l=.1, _t=q, _salle=[2.6, .8, .5], g=-19) for k, q in enumerate((2.4, 6.1, 9.8, 14.2, 18.9))]), large=1, st=1, boucle=1, v=.45, l=20, kb=64)
s('casier_ouvre', M(K(RP + 'metalLatch', r=.85, g=0), K(W + 'metal_open_01', r=.9, t=.05, g=-1), E('5-177779-A', de=.2, a=.95, r=.95, hp=350, t=.1, g=-5, fo=.15), K(W + 'metal_sheet_06', r=.85, t=.42, g=-4), salle=[1., .2, .6]), M(K(RB + 'lock_02', r=.85, g=0), K(W + 'metal_sheet_03', r=.8, t=.06, g=-2), E('4-107120-A', a=.8, r=.85, hp=350, t=.08, g=-5, fo=.15), K(BR + 'metal_hit_06', r=.8, t=.45, g=-8), salle=[1., .2, .6]), v=.65, var=.05, echo=.3)
s('casier_ferme', M(K(W + 'metal_sheet_01', r=.85, g=0), K(I + 'impactPlate_medium_001', r=.8, g=0), K(RP + 'metalLatch', r=.8, t=.05, g=-1), K(W + 'metal_sheet_06', r=.8, t=.07, g=-7), Z('boum', 190, l=.4, f=(120, 58), chute=.1, clac=.3, g=-4), salle=[1.1, .22, .6]), M(K(W + 'metal_sheet_04', r=.85, g=0), K(I + 'impactPlate_medium_003', r=.78, g=0), K(RP + 'metalLatch', r=.75, t=.06, g=-1), K(W + 'metal_sheet_03', r=.82, t=.08, g=-7), Z('boum', 191, l=.4, f=(116, 56), chute=.1, clac=.3, g=-4), salle=[1.1, .22, .6]), v=.75, var=.05, echo=.35)
s('casier_coup', *[M(K(I + 'impactPlate_heavy_00%d' % i, r=.85, pic=.006, g=1), K(W + 'metal_sheet_0%d' % (5, 1, 4)[i], r=.75, pic=.01, g=0), K(BR + 'metal_hit_0%d' % (4, 5, 2)[i], r=.8, pic=.008, g=0), K(I + 'impactTin_medium_00%d' % i, r=.8, t=.01, g=-5), Z('boum', 192 + i, l=.7, f=(130, 46), chute=.22, clac=.6, queue=.5, g=1), K(W + 'metal_sheet_06', r=.9 + .1 * i, t=.05, g=-8), K(RP + 'metalLatch', r=.7, t=.12 + .03 * i, g=-9), salle=[1.1, .22, .6]) for i in range(3)], v=1, var=.05, plein=1, l=1.8, fo=.6, echo=.4)
@son
def bribes(r, l=16.5):  # une annonce qui repasse, trop abîmée pour être comprise : la voix vient par morceaux, à l'envers ou trop lente
    n = int(l * SR); o = np.zeros(n + SR); q = .6
    while q < l - 2.2:
        d = r.uniform(.5, 1.9); x = Y.parole(r, d, 'voix', r.uniform(105, 190), r.uniform(3.2, 5.4), r.uniform(.9, 1.15), .12, .25, .3); x = norme(x)[::-1 if r.random() < .55 else 1]
        k = int(r.uniform(.05, .11) * SR); g = np.repeat(r.random(len(x) // k + 1) > .28, k)[:len(x)].astype('f8'); g = passe(g, None, 60, 1); ajoute(o, q, x * g * np.minimum(1, np.arange(len(x)) / 900), r.uniform(.5, 1.)); q += d + r.uniform(.25, 1.9)
    return Y.cloches_eq(passe(o[:n], 420, 2700), (1300, 1.4, 6))
s('radio_ecole', M(Z('bribes', 7, _sat=2.4, g=-3), Z('ondes_courtes', 67, l=16.5, g=-2), Z('parasites', 68, l=16.5, voix=.25, coupures=40, g=-4), Z('arc', 69, l=16.5, dens=5, corps=.1, chute=60., _hp=700, _lp=4200, g=-17), salle=[.7, .18, .5]), boucle=1, v=.7, l=14, echo=.3)
@son
def clignote(r, l=1.8, fin=1.2, f=100.):  # un tube qui lutte : il se rallume de moins en moins longtemps
    n = int(l * SR); x = norme_e(Y.fait('neon_b', int(fin * 100), l=l, f=f, grain=.8)); g = np.zeros(n); q = 0.
    while q < fin: d = r.uniform(.03, .16) * (1.3 - q / fin); g[int(q * SR):int((q + d) * SR)] = r.uniform(.5, 1.); q += d + r.uniform(.03, .15) * (.5 + q / fin)
    h = np.diff(g, prepend=0) > .2; o = x[:n] * passe(g, None, 180, 1)
    for i in np.nonzero(h)[0]: ajoute(o, i / SR, sec(r, (2100, 3600, 6100), (.03, .02, .012), (1, .7, .5), 1., .15), 3.)
    return o
s('neon_meurt', *[M(Z('clignote', 201 + i, l=q + .5, fin=q, f=100, g=0), Z('arc', 31 + i, l=.6, dens=80, chute=.16, _t=q, g=0), K(BR + 'glass_hit_02', r=.95 - .08 * i, t=q + .01, g=-3), Z('energie', 25 + i, l=.7, f=(60, 420), sens=-1, clair=3000, _t=q, g=-7), K(R1 + 'switch_02', r=.8, t=q, g=-5), *([K(BR + 'glass_falling_03', r=1., t=q + .3, g=-10)] if i == 1 else []), salle=[.9, .2, .6]) for i, q in enumerate((.9, 1.35, .55))], v=.65, var=.05, echo=.3)
# ── la porte qui n'est pas là : du signal, pas de la matière
s('glitch_porte', M(Z('rupture', 71, l=12.5, f=58, grain=.4, metal=.3, mod=5., g=0), Z('numerique', 72, l=12.5, dens=9, grave=.7, clair=5200, g=-7), Z('bourdon', 73, l=12.5, f=55, notes=(0, 1, 7, 13), clair=900, vie=.4, air=.2, g=-2), Z('chuchotis', 74, l=12.5, n=3, inv=1, dist=.4, g=-13), Z('neon_b', 75, l=12.5, f=100, grain=1., _trem=[11., .8], g=-13)), boucle=1, v=.8, l=10, echo=.25)
s('glitch_saut', *[M(Z('numerique', 76 + i, l=q, dens=44, grave=.6, clair=9000, g=0), K(IF + 'glitch_00%d' % (1 + i), r=.7, g=-2), Z('rupture', 79 + i, l=q, f=74 + 20 * i, sens=(-1) ** i, grain=.7, g=-1), Z('boum', 195 + i, l=.5, f=(160, 46), chute=.14, clac=1.2, sale=1.2, g=1), K(SF + 'teleport_01', r=.5 + .15 * i, a=.4, g=-7), Z('arc', 82 + i, l=.35, dens=120, chute=.12, _hp=500, g=-3), sat=2.2, env=[[0, 1], [q - .03, 1], [q, 0], [2, 0]], salle=[.5, .06, .7], l=q + .16) for i, q in enumerate((.42, .6, .34))], v=.9, var=.12, plein=1, fo=.05)
s('glitch_ferme', M(Z('rupture', 85, l=1.25, f=92, sens=-1, grain=.7, g=0), Z('whoosh', 86, l=1.2, f=(2600, 900, 140), pic=.92, larg=.9, corps=1.6, g=0), Z('numerique', 87, l=1.15, dens=34, grave=.5, g=-4), K(SF + 'teleport_02', inv=1, r=.62, a=1.0, g=-5), M(Z('boum', 198, l=1.3, f=(130, 30), chute=.5, clac=1., queue=.7, g=4), K(I + 'impactPlate_heavy_002', r=.5, pic=.006, g=0), K(R1 + 'slam_03', r=.55, pic=.006, g=1), t=1.2, g=5), Z('arc', 88, l=.5, dens=70, chute=.15, _t=1.22, g=-8), sat=1.7, salle=[1.4, .16, .4]), v=1, plein=1, l=2.8, fo=.9, pic=1.2)
s('sursaut_foret', M(K(W + 'wood_breaking_02', r=.52, pic=.004, g=2), K(BR + 'wood_breaking_03', r=.55, pic=.006, g=0), Z('boum', 199, l=1.9, f=(150, 30), chute=.8, clac=1.1, sale=1., queue=.8, g=3), Z('cuivre', 63, l=1.9, f=73.4, notes=(0, 1, 6, 13), att=.004, tenue=.3, chute=.8, clair=3800, g=2), Z('cri', 39, l=1.5, f=((0, 300), (.08, 900), (.5, 760), (1, 190)), v=('a', 'i'), taille=1.4, rauque=.95, sous=.7, souffle=1., att=.004, g=0), K(CR + 'scream_01', r=.55, etire=1.3, g=-3), Z('archets', 29, l=1.6, f=466, notes=(0, 1, 6, 7), att=.003, chute=.7, g=0), TW('leaves01', r=.6, t=.03, g=-8), sat=1.9, salle=[1.8, .22, .4]), v=1, plein=1, gf=5, l=2.15, fo=.8)
# ── en plus : les pas de la joueuse dans les feuilles mortes, une branche qui casse
s('pas_feuilles', *[M(TW('leaves0%d' % (1 + i % 2), r=.92 + .06 * i, g=0), K(I + 'footstep_grass_00%d' % i, r=.95, g=-3), K(I + 'impactSoft_medium_00%d' % i, r=1.05, g=-9), *([K(W + 'wood_cracking_01', r=1.1, t=.05, g=-13)] if i % 2 else [])) for i in range(5)], v=.45, var=.14)
s('branche', *[M(K(q, r=.8, g=0), K(I + 'footstep_snow_00%d' % (1 + 2 * i), r=.9, t=.04, g=-6), TW('leaves02', r=.9, t=.08, g=-10), salle=[.9, .2, .3]) for i, q in enumerate((W + 'wood_cracking_02', BR + 'wood_breaking_04'))], v=.65, var=.08, echo=.2)
import sons_bal  # les sons de la cassette 02 s'ajoutent à la liste
