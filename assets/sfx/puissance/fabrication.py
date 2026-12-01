"""Fabrication de la banque de bruitages « puissance » à partir des téléchargements bruts.

AUCUN son n'est généré ici : on lit des enregistrements téléchargés (assets/sfx/_raw/, non versionné) et on ne fait que :
découper (un événement ou une fenêtre), enlever le silence de début/fin, fondu 5 ms (entrée) / 10 ms (sortie),
passer en 48 kHz 16 bits (mono si la source est mono ou en fausse stéréo), normaliser la crête à -1 dBFS.

usage : python3 -I assets/sfx/puissance/fabrication.py      (depuis la racine du dépôt)
Écrit assets/sfx/puissance/<sous-dossier>/*.wav, catalog.json (global + un par sous-dossier), CREDITS.txt,
et le rapport de contrôle assets/sfx/_raw/puissance_controle.json.

Contrôles (passe de vérification du 1er déc. 2026) :
- écrêtage : on mesure, sur l'extrait SOURCE (avant rééchantillonnage), les paliers d'échantillons identiques collés
  à la crête ; palier >= 8 échantillons ou >= 10 paliers de 3+ => extrait REJETÉ (son saturé), noté dans le rapport ;
  sources ogg/mp3 : crête décodée > +0,34 dB (1,04) ou >= 20 échantillons à pleine échelle => écrêtée avant compression ;
  son ponctuel dont la crête est atteinte >= 20 fois au même niveau => limiteur / écrêtage, rejeté ;
- attaque : pour tout son non continu, la tête est coupée 4 ms avant le premier instant où le niveau (RMS 5 ms)
  arrive à -30 dB de son maximum => le son démarre pile sur l'attaque (fondu d'entrée 5 ms) ;
- rejets manuels (paramètre rejet=…) : source signalée saturée par son auteur, ou fabriquée par ordinateur
  (fiche BigSoundBank « Conditions : Computer ») ;
- les noms de fichiers (préfixe_NN) sont attribués APRÈS les rejets : numérotation continue.
"""
import os, sys, json, glob
sys.dont_write_bytecode = True
import numpy as np
import soundfile as sf
import librosa

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from outils_audio import (SR, PEAK, load, to48k, envelope, split_events, trim, fades, plateau_ratio, tonal_ratio,
                          harmonic_regularity)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, 'assets/sfx/_raw')
OUT = HERE

# --------------------------------------------------------------------------------------------
# Sources (licence vérifiée sur la page de chaque pack, décembre 2026)
# --------------------------------------------------------------------------------------------
OGA = 'https://opengameart.org/content/'
BSB_LIC = 'CC0 1.0 (domaine public)'
PACKS = {
    'bsb': dict(pack='BigSoundBank / La Sonothèque', auteur='Joseph Sardin', licence=BSB_LIC),
    'rd_bang': dict(pack='25 CC0 bang / firework SFX', auteur='rubberduck', licence='CC0',
                    source=OGA + '25-cc0-bang-firework-sfx'),
    'qubo_bangs': dict(pack='3 Background Crash Explosion Bang Sounds', auteur='qubodup (Iwan Gabovitch)',
                       licence='CC-BY 3.0 (page multi-licence CC-BY 3.0 / GPL : on utilise CC-BY 3.0)',
                       source=OGA + '3-background-crash-explosion-bang-sounds'),
    'rd_75': dict(pack='75 CC0 breaking / falling / hit sfx', auteur='rubberduck', licence='CC0',
                  source=OGA + '75-cc0-breaking-falling-hit-sfx'),
    'rd_100': dict(pack='100 CC0 metal and wood SFX', auteur='rubberduck', licence='CC0',
                   source=OGA + '100-cc0-metal-and-wood-sfx'),
    'inspectorj': dict(pack='Thunder, Very Close, Rain, 01', auteur='InspectorJ', licence='CC-BY 3.0',
                       source=OGA + 'thunder-very-close-rain-01'),
    'wuxia': dict(pack='Rain + Long Thunder', auteur='WuxiaScrub', licence='CC0', source=OGA + 'rain-long-thunder'),
    'soundimage': dict(pack='Soundimage.org – SFX Weather (Thunder_6-13-22)', auteur='Eric Matyas (www.soundimage.org)',
                       licence='Soundimage : libre avec attribution obligatoire (« Sound effects: Eric Matyas, www.soundimage.org »)',
                       source='https://soundimage.org/sfx-weather/'),
    'arwen': dict(pack='Storm Arwen 2022', auteur='Tsorthan Grove', licence='CC0', source=OGA + 'storm-arwen-2022'),
    'windloop': dict(pack='Wind Loop', auteur='InspectorJ (enregistrement), mis en boucle par AntumDeluge (Jordan Irwin)',
                     licence='CC-BY 3.0', source=OGA + 'wind-loop'),
    'vacseal': dict(pack='Vacuum/Pressure Seal Opening', auteur='dklon', licence='CC-BY 3.0',
                    source=OGA + 'vacuumpressure-seal-opening'),
    'antum_fire': dict(pack='Fire Crackling', auteur='AntumDeluge (Jordan Irwin)', licence='CC0', source=OGA + 'fire-crackling'),
    'qubo_fire': dict(pack='Fire Loop', auteur='qubodup (Iwan Gabovitch)', licence='CC-BY 3.0', source=OGA + 'fire-loop'),
    'qubo_flare': dict(pack='Flare ignition', auteur='qubodup (Iwan Gabovitch)', licence='CC0', source=OGA + 'flare-ignition'),
    'torch': dict(pack='Torch Fire Spell', auteur='spookymodem', licence='CC-BY 3.0', source=OGA + 'torch-fire-spell'),
    'gq_cine': dict(pack='Free Cinematic Sound Effects (série « Designed Fire »)', auteur='Gregor Quendel',
                    licence='CC-BY 4.0', source=OGA + 'free-cinematic-sound-effects'),
    'gryc': dict(pack='Background Rumble Noise', auteur='gryc', licence='CC-BY 3.0', source=OGA + 'background-rumble-noise'),
    'bmac_elec': dict(pack='Electricity Sound Effects', auteur='BMacZero (Brian MacIntosh)', licence='CC0',
                      source=OGA + 'electricity-sound-effects-0'),
    'spooky_bottle': dict(pack='Breaking Bottle', auteur='spookymodem', licence='CC-BY 3.0', source=OGA + 'breaking-bottle'),
    'spooky_wood': dict(pack='Wooden Debris', auteur='spookymodem', licence='CC-BY 3.0', source=OGA + 'wooden-debris'),
    'workshop': dict(pack='68 Workshop Sounds', auteur='bart (Bart Kelsey)', licence='CC0', source=OGA + '68-workshop-sounds'),
    # --- ajouts de la passe de vérification (licence revérifiée sur chaque page OpenGameArt, 1er déc. 2026) ---
    'gq_thunder': dict(pack='Thunder / Lightning Ambience - Field Recording', auteur='Gregor Quendel', licence='CC-BY 4.0',
                       source=OGA + 'thunder-lightning-ambience-field-recording'),
    'gq_rocks': dict(pack='Free Cinematic Sound Effects (série « Designed Rocks »)', auteur='Gregor Quendel',
                     licence='CC-BY 4.0', source=OGA + 'free-cinematic-sound-effects'),
    'gq_mecha': dict(pack='Free Cinematic Sound Effects (série « Designed Mecha »)', auteur='Gregor Quendel',
                     licence='CC-BY 4.0', source=OGA + 'free-cinematic-sound-effects'),
    'gq_plastic': dict(pack='Free Cinematic Sound Effects (série « Designed Plastic »)', auteur='Gregor Quendel',
                       licence='CC-BY 4.0', source=OGA + 'free-cinematic-sound-effects'),
    'thimras': dict(pack='Battle at sea', auteur='Thimras', licence='CC0', source=OGA + 'battle-at-sea'),
    'till_glass': dict(pack='Glass Break', auteur='Till Behrend', licence='CC0', source=OGA + 'glass-break'),
    'ignasd_ice': dict(pack='Ice breaking/shattering', auteur='IgnasD', licence='CC0', source=OGA + 'ice-breakingshattering'),
    'rd_sfx1': dict(pack='100 CC0 SFX', auteur='rubberduck', licence='CC0', source=OGA + '100-cc0-sfx'),
    'rd_sfx2': dict(pack='100 CC0 SFX #2', auteur='rubberduck', licence='CC0', source=OGA + '100-cc0-sfx-2'),
    'legit_fire': dict(pack='Fire Staff Sound Effects', auteur='LEGIT Audio', licence='CC0',
                       source=OGA + 'fire-staff-sound-effects'),
    'qubo_dull': dict(pack='Dull explosion', auteur='qubodup (Iwan Gabovitch)', licence='CC0', source=OGA + 'dull-explosion'),
}
BSB_META = json.load(open(os.path.join(HERE, '_sources_bsb.json')))

# --------------------------------------------------------------------------------------------
# Sélection
# --------------------------------------------------------------------------------------------
ITEMS = []


def add(sub, prefix, src, pack, desc, tags, intensite, ev=None, t0=None, t1=None, gap=0.12, tail=0.4, reel=True,
        head_db=45, tail_db=55, note=None, cont=None, maxdur=None, rejet=None):
    name = prefix  # le numéro (_NN) est ajouté dans main(), après les rejets
    bsb = None
    if pack == 'bsb':
        bsb = src
        src = glob.glob(os.path.join(RAW, 'bsb', f'{int(src):04d}.*'))
        src = src[0] if src else os.path.join(RAW, 'bsb', f'{int(bsb):04d}.???')
    if cont is None:  # son continu (ambiance, texture) : on ne coupe pas le « silence », il n'y en a pas
        cont = any(w in prefix for w in CONTINUS)
    if cont and t0 is not None and t1 is not None and t1 - t0 > MAX_CONTINU:
        t1 = t0 + MAX_CONTINU  # textures continues : 10 s suffisent (le moteur les boucle / enchaîne), poids du dépôt
    ITEMS.append(dict(sub=sub, name=name, src=src, pack=pack, desc=desc, tags=tags, intensite=intensite, ev=ev, t0=t0,
                      t1=t1, gap=gap, tail=tail, bsb=bsb, reel=reel, head_db=head_db, tail_db=tail_db, note=note, cont=cont,
                      maxdur=maxdur, prefix=prefix, rejet=rejet))


MAX_CONTINU = 10.0
CONTINUS = ['vent_continu', 'sifflement_vent', 'jet_vapeur', 'souffle_continu', 'aspiration', 'crepitement', 'brasier',
            'tornade_feu', 'propagation_feu', 'arc_continu', 'bourdonnement', 'grondement', 'aura', 'charge_longue',
            'magie_etincelles', 'tremblement', 'en_chaine', 'metal_decoupe', 'passage_puissant', 'rafale', 'decharge_cloture',
            'souffle_flamme']


R = RAW
RB = R + '/oga_25-cc0-bang-firework-sfx/x_25-CC0-bang-sfx/'
QB = R + '/oga_3-background-crash-explosion-bang-sounds/x_qubodup-Bangs/qubodup-Bangs/flac/'
R75 = R + '/oga_75-cc0-breaking-falling-hit-sfx/x_sfx_breaking_and_falling/bfh1_'
R100 = R + '/oga_100-cc0-metal-and-wood-sfx/x_100-CC0-wood-metal-SFX/'
WS = R + '/oga_68-workshop-sounds/x_workshop/workshop/workshop - '
GQ = (R + '/oga_free-cinematic-sound-effects/x_gregor_quendel_-_free_cinematic_sound_effects_-_mp3/'
      'Gregor Quendel - Designed Series - Free Downloads/Gregor Quendel - Designed Fire - Free Sounds/Gregor Quendel - Designed Fire - ')
GQ_NOTE = ('design sonore de Gregor Quendel (série « Designed Fire », textures de feu retravaillées) ; '
           'spectrogramme vérifié : texture de bruit organique, sans raie tonale ni balayage d’oscillateur')

# ================================ EXPLOSIONS ================================
for i in ['1137', '1138', '1139', '1140']:
    add('explosions', 'petard', i, 'bsb', 'Pétard à mèche qui explose en plein air : détonation sèche et claquante, petit écho.',
        ['explosion', 'petard', 'detonation', 'petite', 'claquement'], 'moyenne', tail=1.0)
for k in [0, 2, 4]:
    add('explosions', 'petard_leger', '0919', 'bsb', 'Petit pétard de Noël (à tirer à la main) : « pan » léger et sec.',
        ['explosion', 'petard', 'petite', 'pop', 'comique'], 'faible', ev=k, tail=0.6)
for k in [1, 3]:
    add('explosions', 'petard_claque', '0550', 'bsb', 'Pétard claque-doigts jeté au sol : minuscule détonation qui claque.',
        ['explosion', 'claque', 'tres_petite', 'pop', 'etincelle'], 'faible', ev=k, tail=0.3)
for f in ['bang_01', 'bang_03', 'bang_05', 'bang_07', 'bang_09']:
    add('explosions', 'explosion_petite', RB + f + '.ogg', 'rd_bang',
        'Détonation de pétard / feu d’artifice enregistrée en extérieur : petite explosion franche avec écho.',
        ['explosion', 'petite', 'detonation', 'bang', 'echo'], 'moyenne', tail=1.5)
add('explosions', 'explosion_petite', QB + 'qubodup-BangShort.ogg', 'qubo_bangs',
    'Explosion courte mixée à partir de vrais pétards du Nouvel An : boum bref avec craquement.',
    ['explosion', 'petite', 'courte', 'craquement'], 'moyenne', tail=1.5)
for f in ['cannon_01', 'cannon_02', 'cannon_03', 'cannon_04', 'cannon_05']:
    add('explosions', 'explosion_moyenne', RB + f + '.ogg', 'rd_bang',
        'Gros pétard « canon » enregistré en extérieur : explosion grave et ronde, avec réverbération naturelle.',
        ['explosion', 'moyenne', 'grave', 'canon', 'boum'], 'forte', tail=2.0)
for f in ['fw_01', 'fw_03', 'fw_05', 'fw_06']:
    add('explosions', 'explosion_moyenne', RB + f + '.ogg', 'rd_bang',
        'Bombe de feu d’artifice qui éclate : détonation puissante suivie de crépitements d’étincelles.',
        ['explosion', 'moyenne', 'feu_artifice', 'crepitement', 'eclat'], 'forte', tail=2.0)
add('explosions', 'explosion_moyenne', QB + 'qubodup-BangMid.ogg', 'qubo_bangs',
    'Explosion moyenne mixée à partir de vrais pétards du Nouvel An : boum et fracas.',
    ['explosion', 'moyenne', 'fracas'], 'forte', tail=2.0)
add('explosions', 'explosion_seche_proche', '1808', 'bsb',
    'Canon effaroucheur agricole (au gaz) à 10 m : détonation très sèche et puissante, sans queue.',
    ['explosion', 'detonation', 'seche', 'proche', 'coup_de_feu'], 'forte', tail=0.3)
for t in [10.45, 19.88, 73.81, 127.34]:
    add('explosions', 'explosion_moyenne', '0826', 'bsb',
        'Mascletà de Valence (pyrotechnie de jour, extrêmement puissante) : une détonation isolée qui résonne entre les immeubles.',
        ['explosion', 'moyenne', 'puissante', 'echo', 'ville'], 'forte', t0=t - 0.05, t1=t + 1.15)
add('explosions', 'explosion_enorme', QB + 'qubodup-BangLong.ogg', 'qubo_bangs',
    'Grosse explosion mixée à partir de vrais pétards du Nouvel An : fracas long, boum grave et débris.',
    ['explosion', 'enorme', 'fracas', 'grave', 'longue'], 'forte', tail=3.0)
add('explosions', 'explosion_enorme', '0826', 'bsb',
    'Mascletà de Valence, salve finale : énorme détonation qui fait trembler l’air, longue résonance.',
    ['explosion', 'enorme', 'onde_de_choc', 'resonance', 'final'], 'forte', t0=267.85, t1=270.9)
add('explosions', 'explosion_enorme', '0826', 'bsb',
    'Mascletà de Valence, avant-dernier coup : explosion massive et grave avec queue qui roule.',
    ['explosion', 'enorme', 'grave', 'resonance'], 'forte', t0=270.92, t1=272.85)
add('explosions', 'explosion_enorme', '0826', 'bsb',
    'Mascletà de Valence, dernier coup (le plus fort) : détonation énorme puis l’écho qui roule sur la ville.',
    ['explosion', 'enorme', 'onde_de_choc', 'echo', 'final'], 'forte', t0=272.86, t1=276.5)
add('explosions', 'explosion_enorme', '0831', 'bsb',
    'Feu d’artifice en ville (Espagne) : la plus grosse bombe du bouquet, explosion énorme et longue résonance.',
    ['explosion', 'enorme', 'feu_artifice', 'resonance'], 'forte', t0=181.1, t1=185.6)
add('explosions', 'explosion_enorme', '0831', 'bsb',
    'Feu d’artifice en ville : grosse bombe qui éclate, détonation profonde et écho.',
    ['explosion', 'enorme', 'feu_artifice', 'echo'], 'forte', t0=137.85, t1=140.8)
add('explosions', 'explosion_enorme', RB + 'fw_04.ogg', 'rd_bang',
    'Grosse bombe de feu d’artifice : détonation lourde puis pluie de crépitements.', ['explosion', 'enorme', 'crepitement'],
    'forte', tail=2.5)
add('explosions', 'explosions_en_chaine', '0826', 'bsb',
    'Mascletà, « terremoto » final : déluge continu de détonations, le sol et l’air vibrent (barrage d’explosions).',
    ['explosion', 'en_chaine', 'barrage', 'tremblement', 'continu', 'chaos'], 'forte', t0=229.4, t1=241.0)
add('explosions', 'explosions_en_chaine', '0831', 'bsb',
    'Bouquet final de feu d’artifice : explosions rapprochées qui s’enchaînent pendant une dizaine de secondes.',
    ['explosion', 'en_chaine', 'barrage', 'feu_artifice'], 'forte', t0=145.3, t1=156.0)
add('explosions', 'explosions_en_chaine', '2672', 'bsb',
    'Bouquet final de feu d’artifice à Cauterets (montagne) : rafale de détonations qui résonnent dans la vallée.',
    ['explosion', 'en_chaine', 'barrage', 'echo', 'vallee'], 'forte', t0=76.3, t1=83.0)
add('explosions', 'crepitement_etincelles', RB + 'fw_loop.ogg', 'rd_bang',
    'Crépitements de feu d’artifice en continu (pétillement de centaines de petites explosions) — se boucle.',
    ['explosion', 'crepitement', 'etincelles', 'continu', 'boucle'], 'moyenne', t0=0, t1=14.85)
add('explosions', 'explosion_lointaine', '1023', 'bsb',
    'Canon effaroucheur entendu de loin : boum sourd qui roule dans la campagne (écho de plusieurs secondes).',
    ['explosion', 'lointaine', 'sourde', 'echo', 'distance'], 'moyenne', tail=4.0)
add('explosions', 'explosion_lointaine', '1806', 'bsb',
    'Canon effaroucheur à 250 m : détonation lointaine, sèche et brève.', ['explosion', 'lointaine', 'seche', 'distance'],
    'faible', tail=0.6)
add('explosions', 'explosion_lointaine', '1807', 'bsb',
    'Canon effaroucheur à 150 m : détonation moyennement lointaine, sèche.', ['explosion', 'lointaine', 'seche', 'distance'],
    'faible', tail=0.6)
add('explosions', 'explosion_lointaine', '2672', 'bsb',
    'Feu d’artifice entendu à distance dans une vallée : petite détonation étouffée et son écho.',
    ['explosion', 'lointaine', 'echo', 'vallee', 'etouffee'], 'faible', t0=10.4, t1=12.4)

# ================================ DÉBRIS / EFFONDREMENT ================================
for f in ['rock_falling_02', 'rock_falling_04', 'rock_falling_06', 'rock_falling_08']:
    add('debris', 'retombee_pierres', R75 + f + '.ogg', 'rd_75',
        'Morceaux de pierre qui retombent et rebondissent au sol (retombées après une explosion).',
        ['debris', 'pierre', 'retombee', 'chute'], 'moyenne')
for f in ['falling_01', 'falling_02', 'falling_04', 'falling_05', 'falling_07']:
    add('debris', 'retombee_debris', R75 + f + '.ogg', 'rd_75',
        'Objets durs qui tombent et s’éparpillent : débris divers qui retombent.', ['debris', 'retombee', 'chute', 'divers'],
        'moyenne')
for f in ['breaking_01', 'breaking_02', 'breaking_03']:
    add('debris', 'cassure', R75 + f + '.ogg', 'rd_75', 'Objet dur qui se brise net : craquement de cassure.',
        ['cassure', 'craquement', 'debris'], 'moyenne')
add('debris', 'eboulis_gravats', '1634', 'bsb',
    'Brouette de gravier calcaire renversée : gravats qui se déversent d’un coup et roulent (effondrement de béton, éboulis).',
    ['gravats', 'eboulis', 'effondrement', 'beton', 'pierre'], 'forte', t0=5.3, t1=8.53)
add('debris', 'eboulis_gravats', '1634', 'bsb',
    'Brouette de gravier qui arrive et commence à basculer : premiers gravats qui glissent et tombent.',
    ['gravats', 'eboulis', 'glissement', 'pierre'], 'moyenne', t0=2.15, t1=5.2)
for i in ['1643', '1644', '1645']:
    add('debris', 'eclats_ceramique', i, 'bsb', 'Assiette qui tombe sur du béton et éclate en morceaux : éclats durs et cliquetants.',
        ['eclats', 'ceramique', 'cassure', 'debris'], 'moyenne')
add('debris', 'debris_bois', R + '/oga_wooden-debris/Moving Wood.wav', 'spooky_wood',
    'Débris de bois remués et déplacés : planches et morceaux qui s’entrechoquent (décombres).',
    ['debris', 'bois', 'decombres', 'remue'], 'faible')
add('debris', 'effondrement', '1441', 'bsb',
    'Camion qui déverse 10 stères de bûches : énorme fracas de bois qui s’écroule et roule (effondrement massif).',
    ['effondrement', 'fracas', 'enorme', 'bois', 'ecroulement'], 'forte', t0=72.0, t1=80.6)
add('debris', 'effondrement', '1441', 'bsb',
    'Suite du déchargement de bûches : nouvel écroulement massif qui dure, débris qui roulent.',
    ['effondrement', 'fracas', 'bois', 'long'], 'forte', t0=86.0, t1=96.7)
add('debris', 'chute_arbre', '2750', 'bsb',
    'Arbre qui s’abat au sol après la tronçonneuse : craquements puis gros impact sourd et branches qui fouettent.',
    ['effondrement', 'impact', 'enorme', 'craquement', 'arbre'], 'forte', t0=17.0, t1=24.5)

# ================================ GRONDEMENTS / SÉISME / ONDE DE CHOC ================================
add('grondements', 'grondement_sol', '2753', 'bsb',
    'Camion enregistré par un micro de contact (Geofón) sur un lampadaire : grondement grave qui monte et vibre, idéal tremblement de terre.',
    ['grondement', 'seisme', 'tremblement', 'vibration', 'grave'], 'forte', t0=1.0, t1=22.0)
add('grondements', 'grondement_sol', '2752', 'bsb',
    'Circulation captée par micro de contact (Geofón) sur un panneau : grondement sourd et vibrant du sol.',
    ['grondement', 'seisme', 'vibration', 'grave', 'sourd'], 'moyenne', t0=4.8, t1=26.5)
add('grondements', 'grondement_sol', '2752', 'bsb',
    'Micro de contact (Geofón) : passage d’un poids lourd transmis par le sol, grondement qui enfle puis s’apaise.',
    ['grondement', 'seisme', 'vibration', 'enfle'], 'moyenne', t0=72.7, t1=95.0)
add('grondements', 'grondement_fond', R + '/oga_background-rumble-noise/background_ambience.wav', 'gryc',
    'Grondement de fond d’un train en marche (enregistré à bord) : roulement grave et continu.',
    ['grondement', 'continu', 'grave', 'fond', 'machine'], 'faible', t0=4.0, t1=25.0,
    note='source en 11 kHz : peu d’aigus, réservé aux graves')
add('grondements', 'passage_puissant', '0120', 'bsb',
    'Passage d’un TGV à pleine vitesse : souffle grave qui enfle, déferle et s’éloigne (onde de choc qui passe).',
    ['onde_de_choc', 'passage', 'souffle', 'grondement', 'vitesse'], 'forte', t0=0.4, t1=14.4)
add('grondements', 'passage_puissant', '0121', 'bsb',
    'Passage d’un TGV : grondement et souffle énormes qui balaient tout, puis décroissent.',
    ['onde_de_choc', 'passage', 'souffle', 'grondement'], 'forte', t0=0.8, t1=17.2)
add('grondements', 'passage_puissant', '1256', 'bsb',
    'Poids lourd à 90 km/h qui passe tout près : grondement et rafale de vent (souffle de passage).',
    ['passage', 'grondement', 'rafale', 'souffle'], 'moyenne')
add('grondements', 'passage_rapide', '0533', 'bsb', 'Scooter qui passe à toute vitesse : vrombissement bref avec effet Doppler.',
    ['passage', 'vitesse', 'doppler', 'vrombissement'], 'moyenne', t0=0.5, t1=5.2)
add('grondements', 'tremblement', '0826', 'bsb',
    'Fin du « terremoto » de la Mascletà : le grondement continu des détonations fait trembler le sol (séisme, cataclysme).',
    ['tremblement', 'seisme', 'grondement', 'chaos', 'continu'], 'forte', t0=246.0, t1=258.0)

# ================================ VENT ================================
for a, b in [(3.4, 10.3), (39.8, 43.5), (50.2, 54.9), (61.9, 68.6)]:
    add('vent', 'rafale', '0146', 'bsb',
        'Rafale de vent forte dans un pin : le vent monte, souffle dans les aiguilles puis retombe.',
        ['vent', 'rafale', 'souffle', 'arbre'], 'moyenne', t0=a, t1=b)
add('vent', 'rafale', '1452', 'bsb', 'Tempête « Miguel » : très forte rafale qui secoue les arbres, rugissement du vent.',
    ['vent', 'rafale', 'tempete', 'forte', 'arbres'], 'forte', t0=87.5, t1=97.0)
add('vent', 'rafale', '1451', 'bsb', 'Tempête « Miguel » : rafale puissante dans les arbres.', ['vent', 'rafale', 'tempete', 'arbres'],
    'forte', t0=16.0, t1=27.0)
add('vent', 'rafale', '0152', 'bsb', 'Vent fort entendu de l’intérieur d’une maison : rafale qui fait craquer la maison.',
    ['vent', 'rafale', 'interieur', 'craquements'], 'moyenne', t0=17.0, t1=28.0)
add('vent', 'vent_continu', '1450', 'bsb', 'Tempête « Miguel » : vent fort et continu dans les arbres.',
    ['vent', 'continu', 'tempete', 'arbres', 'ambiance'], 'moyenne', t0=20.0, t1=40.0)
add('vent', 'vent_continu', '1714', 'bsb', 'Tempête « Ciara » entendue de l’intérieur d’une maison : vent sourd et puissant.',
    ['vent', 'continu', 'tempete', 'interieur', 'sourd'], 'moyenne', t0=30.0, t1=50.0)
add('vent', 'vent_continu', '1716', 'bsb', 'Tempête « Ciara » depuis une dépendance : vent qui hurle et fait vibrer les murs.',
    ['vent', 'continu', 'tempete', 'hurle'], 'moyenne', t0=55.0, t1=75.0)
add('vent', 'vent_continu', '0595', 'bsb', 'Vent bruité (technique de bruitage cinéma) : souffle de vent régulier, sans décor.',
    ['vent', 'continu', 'neutre', 'bruitage'], 'faible', t0=10.0, t1=30.0)
add('vent', 'vent_continu', R + '/oga_storm-arwen-2022/storm_arwen_2022.flac', 'arwen',
    'Tempête Arwen (Royaume-Uni) : vent violent qui siffle et souffle en continu (se boucle).',
    ['vent', 'continu', 'tempete', 'violent', 'sifflement'], 'moyenne', t0=40.0, t1=65.0)
add('vent', 'vent_continu', R + '/oga_wind-loop/wind-01_0.flac', 'windloop', 'Vent continu en extérieur, régulier.',
    ['vent', 'continu', 'exterieur', 'boucle'], 'faible', t0=0.0, t1=20.0)
add('vent', 'vent_continu', '0625', 'bsb', 'Vent fort dans un village : souffle, objets qui bougent.',
    ['vent', 'continu', 'village', 'ambiance'], 'faible', t0=18.0, t1=38.0)
add('vent', 'vent_continu', '0154', 'bsb', 'Vent fort dehors : souffle, feuilles et petits chocs.', ['vent', 'continu', 'feuilles'],
    'moyenne', t0=10.0, t1=30.0)
add('vent', 'sifflement_vent', '0155', 'bsb', 'Vent qui siffle dans une cheminée éteinte : sifflement lugubre.',
    ['vent', 'sifflement', 'cheminee', 'inquietant'], 'faible', t0=0.0, t1=15.0)
add('vent', 'sifflement_vent', '2443', 'bsb', 'Vent qui siffle dans les mâts des bateaux : sifflement aigu et changeant.',
    ['vent', 'sifflement', 'aigu', 'mats'], 'faible', t0=0.0, t1=20.0)
add('vent', 'sifflement_vent', '0147', 'bsb', 'Vent qui siffle par une fenêtre mal fermée.', ['vent', 'sifflement', 'interieur'],
    'faible', t0=0.0, t1=15.0)
for k in [3, 5, 7]:
    add('vent', 'souffle_bref', '0138', 'bsb', 'Jet d’air comprimé bref : « pfff » puissant et court (souffle, dash d’énergie).',
        ['souffle', 'air', 'bref', 'jet'], 'moyenne', ev=k, gap=0.3)
for k in [0, 4]:
    add('vent', 'souffle_puissant', '0138', 'bsb', 'Jet d’air comprimé prolongé : souffle puissant d’une seconde.',
        ['souffle', 'air', 'puissant', 'jet'], 'moyenne', ev=k, gap=0.3)
for k in [9, 6]:
    add('vent', 'souffle_puissant', '0747', 'bsb', 'Soufflette d’air comprimé : souffle violent et sifflant.',
        ['souffle', 'air', 'puissant', 'sifflant'], 'forte', ev=k, gap=0.3)
for k in [2, 0]:
    add('vent', 'souffle_puissant', '0748', 'bsb', 'Air comprimé soufflé sur une pièce d’aluminium : souffle dur et métallique.',
        ['souffle', 'air', 'puissant', 'metallique'], 'forte', ev=k, gap=0.3)
add('vent', 'jet_vapeur', '0227', 'bsb', 'Échappement de vapeur d’une locomotive : énorme « pschhh » puissant.',
    ['vapeur', 'souffle', 'puissant', 'pression', 'locomotive'], 'forte')
add('vent', 'jet_vapeur', '0228', 'bsb', 'Échappement de vapeur de locomotive prolongé : souffle de pression qui dure.',
    ['vapeur', 'souffle', 'pression', 'long'], 'forte')
add('vent', 'jet_vapeur', '0805', 'bsb', 'Vapeur d’une cocotte-minute : sifflement de pression continu.',
    ['vapeur', 'pression', 'sifflement', 'continu'], 'moyenne', t0=10.0, t1=20.0)
add('vent', 'souffle_continu', '0662', 'bsb', 'Sèche-cheveux à pleine puissance avec mouvements : souffle chaud continu et puissant.',
    ['souffle', 'continu', 'puissant', 'air'], 'moyenne', t0=5.0, t1=15.0)
add('vent', 'aspiration', '0721', 'bsb', 'Aspirateur à pleine puissance : aspiration continue et rugissante.',
    ['aspiration', 'continu', 'puissant', 'moteur'], 'moyenne', t0=3.5, t1=8.5)
add('vent', 'aspiration', R + '/oga_vacuumpressure-seal-opening/vacuum_seal_opening.wav', 'vacseal',
    'Ouverture d’un joint sous vide : appel d’air brutal, « pop » puis sifflement d’air aspiré.',
    ['aspiration', 'appel_d_air', 'pop', 'vide'], 'moyenne', cont=False)
add('vent', 'aspiration', '1486', 'bsb', 'Fuite d’air (pneu crevé) : sifflement d’air continu et puissant.',
    ['air', 'fuite', 'sifflement', 'continu'], 'moyenne', t0=0.0, t1=8.0)

# ================================ FEU ================================
for k in [0, 8]:
    add('feu', 'allumage_allumette', '0004', 'bsb', 'Allumette qu’on gratte : frottement, « fffshh » de l’embrasement.',
        ['feu', 'allumage', 'allumette', 'petit'], 'faible', ev=k, tail=1.0)
add('feu', 'allumage_allumette', '1271', 'bsb', 'Allumette craquée qui s’enflamme : grattement puis flamme qui prend.',
    ['feu', 'allumage', 'allumette'], 'faible', t0=3.3, t1=6.5)
for k in [0, 2]:
    add('feu', 'allumage_briquet', '0049', 'bsb', 'Briquet : molette qui frotte et petite flamme.', ['feu', 'allumage', 'briquet', 'petit'],
        'faible', ev=k, tail=0.8)
add('feu', 'allumage_chalumeau', '0930', 'bsb', 'Chalumeau : clic du piézo puis flamme qui s’allume et se met à rugir.',
    ['feu', 'allumage', 'chalumeau', 'rugissement'], 'moyenne', t0=2.6, t1=6.0)
add('feu', 'allumage_chalumeau', '0932', 'bsb', 'Chalumeau oxyacétylénique : « pop » d’allumage puis souffle de flamme.',
    ['feu', 'allumage', 'chalumeau', 'pop'], 'moyenne', t0=1.4, t1=4.6)
add('feu', 'allumage_fusee', R + '/oga_flare-ignition/ignition.flac', 'qubo_flare',
    'Allumage de fusée éclairante (allumette accélérée) : « fshhh » rapide et vif.', ['feu', 'allumage', 'rapide', 'fusee'],
    'moyenne')
add('feu', 'allumage_briquet', '2131', 'bsb', 'Cigarette allumée au briquet : molette, flamme, petite aspiration.',
    ['feu', 'allumage', 'briquet'], 'faible')
for a, b in [(0.2, 0.75), (0.8, 1.45), (1.5, 2.3), (2.35, 3.1), (3.4, 4.3)]:
    add('feu', 'souffle_flamme', R + '/oga_torch-fire-spell/Waving Torch.wav', 'torch',
        'Torche enflammée balancée devant le micro : « vwoosh » de flamme qui fend l’air.',
        ['feu', 'souffle', 'flamme', 'whoosh', 'torche'], 'moyenne', t0=a, t1=b, cont=False)
add('feu', 'souffle_flamme', '0930', 'bsb', 'Chalumeau qui rugit en continu : flamme sous pression, souffle constant.',
    ['feu', 'flamme', 'continu', 'chalumeau', 'pression'], 'moyenne', t0=10.0, t1=18.0)
add('feu', 'souffle_flamme', '0932', 'bsb', 'Chalumeau oxyacétylénique en marche : souffle de flamme puissant et sifflant.',
    ['feu', 'flamme', 'continu', 'sifflant'], 'moyenne', t0=6.0, t1=14.0)
add('feu', 'boule_de_feu', '1340', 'bsb', '350 ml d’essence qui s’embrasent : « WOUMF » de boule de feu puis flammes.',
    ['feu', 'boule_de_feu', 'embrasement', 'woumf', 'essence'], 'forte', t0=0.0, t1=3.0)
add('feu', 'boule_de_feu', '1341', 'bsb', '700 ml d’essence qui s’embrasent : grosse boule de feu soudaine et souffle.',
    ['feu', 'boule_de_feu', 'embrasement', 'essence'], 'forte', t0=0.0, t1=3.5)
add('feu', 'boule_de_feu', '1342', 'bsb', '1 litre d’essence qui s’embrase : énorme « WOUMF » et rugissement des flammes.',
    ['feu', 'boule_de_feu', 'embrasement', 'enorme', 'essence'], 'forte', t0=0.0, t1=4.0)
add('feu', 'boule_de_feu', GQ + 'Impacts - Complex 04.mp3', 'gq_cine', 'Impact de feu : explosion de flammes lourde et grondante.',
    ['feu', 'boule_de_feu', 'impact', 'design'], 'forte', note=GQ_NOTE)
add('feu', 'boule_de_feu', GQ + 'Short - Swoosh Burst Sizzling 01.mp3', 'gq_cine',
    'Jet de flamme qui part en souffle puis grésille : boule de feu lancée.', ['feu', 'boule_de_feu', 'whoosh', 'gresillement', 'design'],
    'forte', note=GQ_NOTE)
add('feu', 'tornade_feu', GQ + 'Swooshes - Burst Evolving 19.mp3', 'gq_cine',
    'Souffle de feu qui gonfle et évolue : tourbillon de flammes.', ['feu', 'tornade', 'souffle', 'tourbillon', 'design'], 'forte',
    note=GQ_NOTE, cont=False)
add('feu', 'tornade_feu', GQ + 'Winds - Swoosh 04.mp3', 'gq_cine', 'Vent de feu : grand souffle de flammes qui tourne et s’éteint.',
    ['feu', 'tornade', 'vent', 'souffle', 'design'], 'forte', note=GQ_NOTE, cont=False)
add('feu', 'tornade_feu', '1342', 'bsb', 'Grand feu d’essence qui ronfle : flammes qui rugissent et tourbillonnent.',
    ['feu', 'tornade', 'rugissement', 'continu', 'essence'], 'forte', t0=8.0, t1=22.0)
add('feu', 'tornade_feu', '0217', 'bsb', 'Poêle à bois « diable » qui ronfle : tirage puissant, grondement de flammes aspirées.',
    ['feu', 'ronflement', 'tirage', 'grondement'], 'moyenne', t0=20.0, t1=35.0)
add('feu', 'propagation_feu', '1343', 'bsb', 'Cercle d’essence qui s’enflamme et se propage autour : flammes qui courent.',
    ['feu', 'propagation', 'flammes', 'cercle'], 'moyenne', t0=0.0, t1=12.0)
add('feu', 'propagation_feu', '1344', 'bsb', 'Cercle d’essence de 1,5 m : le feu part d’un côté et se propage, ça ronfle.',
    ['feu', 'propagation', 'flammes', 'ronflement'], 'moyenne', t0=0.0, t1=15.0)
add('feu', 'brasier', '0987', 'bsb', 'Gros feu de branchages : brasier qui crépite fort.', ['feu', 'brasier', 'crepitement', 'fort'],
    'forte', t0=5.0, t1=20.0)
add('feu', 'brasier', '0988', 'bsb', 'Gros feu de branchages : craquements et flammes hautes.', ['feu', 'brasier', 'crepitement'],
    'forte', t0=20.0, t1=35.0)
add('feu', 'brasier', '0989', 'bsb', 'Gros feu de branchages : brasier intense, branches qui éclatent.',
    ['feu', 'brasier', 'crepitement', 'eclats'], 'forte', t0=60.0, t1=75.0)
add('feu', 'crepitement', '0030', 'bsb', 'Feu de cheminée (foyer fermé) : crépitement calme.', ['feu', 'crepitement', 'calme', 'cheminee'],
    'faible', t0=5.0, t1=20.0)
add('feu', 'crepitement', '2855', 'bsb', 'Feu de cheminée : crépitements et petites braises qui claquent.',
    ['feu', 'crepitement', 'cheminee'], 'faible', t0=30.0, t1=45.0)
add('feu', 'crepitement', '3322', 'bsb', 'Feu bruité (balai, tissu, papier bulle, parapluie) : crépitement de feu net, se boucle.',
    ['feu', 'crepitement', 'bruitage', 'boucle'], 'moyenne', t0=0.0, t1=15.0)
add('feu', 'crepitement', R + '/oga_fire-crackling/fire-1.wav', 'antum_fire', 'Feu qui crépite et pétille.',
    ['feu', 'crepitement', 'court'], 'faible')
add('feu', 'crepitement', R + '/oga_fire-loop/qubodupFireLoop.flac', 'qubo_fire', 'Feu qui brûle (boucle) : flammes et crépitements.',
    ['feu', 'crepitement', 'boucle'], 'faible')
for i in ['1694', '1695', '1696']:
    add('feu', 'gresillement_extinction', i, 'bsb', 'Métal brûlant plongé dans l’eau : « tsssh » de vapeur qui grésille (extinction).',
        ['feu', 'gresillement', 'vapeur', 'extinction', 'tsss'], 'moyenne')
add('feu', 'gresillement_extinction', '0202', 'bsb', 'Gouttes d’eau sur une plaque brûlante : grésillements et vaporisation.',
    ['feu', 'gresillement', 'vapeur', 'chaud'], 'faible', t0=0.1, t1=6.0)

# ================================ ÉLECTRICITÉ ================================
for k in range(4):
    add('electricite', 'arc_electrique', '0952', 'bsb', 'Soudure à l’arc (MIG-MAG), coup court : arc électrique qui crépite et grésille.',
        ['electricite', 'arc', 'gresillement', 'court'], 'forte', ev=k, gap=0.3, tail=0.2)
add('electricite', 'arc_continu', '0950', 'bsb', 'Soudure à l’arc longue : crépitement électrique dense et continu.',
    ['electricite', 'arc', 'continu', 'crepitement'], 'forte', t0=0.3, t1=6.3)
add('electricite', 'arc_continu', '0951', 'bsb', 'Soudure à l’arc longue : grésillement électrique continu, irrégulier.',
    ['electricite', 'arc', 'continu', 'gresillement'], 'forte', t0=1.0, t1=7.0)
add('electricite', 'decharge_tesla', R + '/oga_electricity-sound-effects-0/spark.wav', 'bmac_elec',
    'Étincelle d’un petit générateur Tesla : décharge électrique sèche.', ['electricite', 'decharge', 'tesla', 'etincelle'], 'moyenne')
add('electricite', 'decharge_tesla', R + '/oga_electricity-sound-effects-0/continuousspark.wav', 'bmac_elec',
    'Générateur Tesla : crépitement d’étincelles en rafale très brève.', ['electricite', 'decharge', 'tesla', 'crepitement'], 'moyenne')
add('electricite', 'decharge_cloture', '1252', 'bsb', 'Clôture électrique : décharges sèches régulières (tic… tic…).',
    ['electricite', 'decharge', 'cloture', 'repete'], 'faible', t0=1.4, t1=8.4, cont=False)
add('electricite', 'gresillement', '0134', 'bsb', 'Choc électrique dans une enceinte : crépitements et claquements électriques irréguliers.',
    ['electricite', 'gresillement', 'crepitement', 'court_circuit'], 'moyenne', t0=2.2, t1=6.0)
add('electricite', 'gresillement', '0134', 'bsb', 'Choc électrique dans une enceinte : série de claquements électriques rapprochés.',
    ['electricite', 'gresillement', 'claquements'], 'moyenne', t0=18.4, t1=24.0)
for i in ['2011', '2014', '2015', '2020', '2010', '2008']:
    add('electricite', 'court_circuit', i, 'bsb',
        'Ampli avec un faux contact : craquements électriques secs sur un bourdonnement du secteur (court-circuit, appareil qui grille).',
        ['electricite', 'court_circuit', 'craquement', 'bourdonnement', 'panne'], 'moyenne')
for i in ['2009', '2012']:
    add('electricite', 'court_circuit', i, 'bsb', 'Ampli qui crache : grosse décharge de craquements et ronflement électrique.',
        ['electricite', 'court_circuit', 'craquement', 'ronflement'], 'moyenne', ev=0, gap=0.3, tail=0.3)
for k in [0, 2, 4]:
    add('electricite', 'disjoncteur', '1092', 'bsb', 'Disjoncteur qui saute / se réarme : claquement électromécanique sec.',
        ['electricite', 'disjoncteur', 'clac', 'coupure'], 'moyenne', ev=k, gap=0.3, tail=0.3)
for i in ['2144', '2146']:
    add('electricite', 'ampoule_gresille', i, 'bsb', 'Ampoule défectueuse qui clignote : petits « tsit » électriques aigus.',
        ['electricite', 'ampoule', 'gresillement', 'aigu', 'petit'], 'faible')
add('electricite', 'bourdonnement_ht', '0064', 'bsb', 'Transformateur haute tension : bourdonnement électrique grave et constant.',
    ['electricite', 'bourdonnement', 'haute_tension', 'continu', 'aura'], 'faible', t0=0.5, t1=10.5)
add('electricite', 'bourdonnement_ht', '2437', 'bsb', 'Transformateur haute tension : ronflement électrique puissant avec harmoniques.',
    ['electricite', 'bourdonnement', 'haute_tension', 'continu', 'aura'], 'moyenne', t0=0.5, t1=12.5)
for i in ['2118', '2119']:
    add('electricite', 'bourdonnement_neon', i, 'bsb', 'Néon / transformateur : bourdonnement électrique qui grésille.',
        ['electricite', 'bourdonnement', 'neon', 'gresillement', 'continu'], 'faible', t0=0.2, t1=9.8,
        rejet='fiche BigSoundBank : « Conditions : Computer / Realism : Idealized » = fabriqué par ordinateur, pas un enregistrement')
add('electricite', 'bourdonnement_ht', '1091', 'bsb', 'Compteur électrique : bourdonnement de transformateur, grave et régulier.',
    ['electricite', 'bourdonnement', 'continu', 'grave'], 'faible', t0=0.5, t1=12.5)

# ================================ FOUDRE / TONNERRE ================================
TH = {'2718': ('tonnerre_long', 'Coup de tonnerre isolé (sans pluie) : claquement puis long roulement qui s’éloigne.', 'forte'),
      '3113': ('tonnerre_court', 'Coup de tonnerre court et sec (sans pluie) : claquement de foudre et bref roulement.', 'forte'),
      '3114': ('tonnerre', 'Coup de tonnerre (sans pluie) : craquement puis grondement.', 'forte'),
      '3115': ('tonnerre', 'Coup de tonnerre puissant (sans pluie) : déchirure de la foudre puis roulement.', 'forte'),
      '3116': ('tonnerre_long', 'Coup de tonnerre (sans pluie) : grondement qui roule longtemps.', 'moyenne'),
      '3179': ('tonnerre', 'Coup de tonnerre (sans pluie) : impact de foudre et roulement.', 'forte'),
      '3180': ('tonnerre', 'Coup de tonnerre (sans pluie) : claquement immédiat puis grondement.', 'forte'),
      '3181': ('tonnerre_long', 'Coup de tonnerre (sans pluie) : très long roulement, plusieurs vagues.', 'forte'),
      '3182': ('tonnerre_long', 'Coup de tonnerre (sans pluie) : grondement puissant et long.', 'forte'),
      '3183': ('tonnerre_long', 'Coup de tonnerre (sans pluie) : roulement grave qui s’étire.', 'moyenne'),
      '3184': ('tonnerre_long', 'Coup de tonnerre (sans pluie) : grondement profond et long.', 'forte')}
for i, (pref, d, inten) in TH.items():
    add('foudre', pref, i, 'bsb', d, ['foudre', 'tonnerre', 'orage', 'grondement'], inten, tail_db=36,
        maxdur=18)
add('foudre', 'tonnerre_proche', R + '/oga_thunder-very-close-rain-01/Thunder, Very Close, Rain, 01.wav', 'inspectorj',
    'Foudre qui tombe tout près (pluie en fond) : claquement violent et immédiat puis grondement.',
    ['foudre', 'tonnerre', 'proche', 'claquement', 'pluie'], 'forte', t0=0.9, t1=12.8)
add('foudre', 'tonnerre_pluie', R + '/oga_rain-long-thunder/rain-thunder.ogg', 'wuxia',
    'Pluie forte puis gros coup de tonnerre long.', ['foudre', 'tonnerre', 'pluie', 'orage', 'long'], 'forte', t0=19.5, t1=44.3, maxdur=18)
add('foudre', 'tonnerre_vent', R + '/soundimage_puissance/Thunder_6-13-22.mp3', 'soundimage',
    'Coup de tonnerre et le vent qui se lève (orage qui arrive).', ['foudre', 'tonnerre', 'vent', 'orage'], 'moyenne',
    t0=4.5, t1=20.0)

# ================================ CHARGE / MONTÉE EN PUISSANCE / AURA ================================
for a, b in [(0.0, 3.0), (12.3, 15.3), (26.7, 29.7)]:
    add('charge', 'montee_puissance', '0721', 'bsb', 'Aspirateur qui démarre : moteur qui monte en régime en sifflant (charge d’énergie).',
        ['charge', 'montee', 'moteur', 'demarrage', 'sifflement'], 'moyenne', t0=a, t1=b)
for a, b in [(8.4, 12.3), (22.6, 26.7), (44.5, 48.3)]:
    add('charge', 'descente_puissance', '0721', 'bsb', 'Aspirateur qu’on coupe : moteur qui ralentit et s’éteint (perte d’énergie).',
        ['charge', 'descente', 'moteur', 'arret', 'extinction'], 'moyenne', t0=a, t1=b)
for a, b in [(0.0, 2.6), (7.8, 10.4), (21.0, 23.6)]:
    add('charge', 'montee_puissance', '0853', 'bsb', 'Disqueuse de 230 mm qui démarre : montée en régime aiguë et agressive.',
        ['charge', 'montee', 'moteur', 'aigu', 'agressif'], 'forte', t0=a, t1=b)
for a, b in [(3.6, 7.8), (16.4, 21.0), (30.5, 35.0)]:
    add('charge', 'descente_puissance', '0853', 'bsb', 'Disqueuse qu’on relâche : le disque ralentit en sifflant vers le grave.',
        ['charge', 'descente', 'moteur', 'ralentit'], 'moyenne', t0=a, t1=b)
for f in ['drill2', 'drill4', 'drill5', 'drill long']:
    add('charge', 'montee_puissance', WS + f + '.wav', 'workshop', 'Perceuse électrique qui monte en régime : vrombissement qui grimpe.',
        ['charge', 'montee', 'moteur', 'vrombissement'], 'moyenne')
add('charge', 'montee_puissance', '2680', 'bsb', 'Sèche-cheveux qu’on allume puis qu’on passe en vitesse 2 : souffle qui grossit.',
    ['charge', 'montee', 'souffle', 'moteur'], 'moyenne', t0=12.0, t1=17.0)
add('charge', 'charge_longue', '1487', 'bsb', 'Compresseur électrique qui se charge : moteur qui force, régime qui évolue (accumulation).',
    ['charge', 'continu', 'moteur', 'accumulation'], 'moyenne', t0=0.0, t1=12.0)
add('charge', 'charge_longue', '0856', 'bsb', 'Petit compresseur qui se charge : ronronnement mécanique qui peine (tension qui monte).',
    ['charge', 'continu', 'moteur', 'tension'], 'moyenne', t0=0.0, t1=12.0)
add('charge', 'aura', '1109', 'bsb', 'Bol tibétain qu’on fait chanter par frottement : note qui gonfle et vibre (aura, concentration).',
    ['aura', 'vibration', 'mystique', 'continu', 'concentration'], 'faible', t0=2.0, t1=22.0)
add('charge', 'aura', '3226', 'bsb', 'Éolienne qui tourne vite : souffle pulsé des pales (rotation d’énergie, tourbillon).',
    ['aura', 'pulsation', 'rotation', 'souffle', 'continu'], 'faible', t0=0.0, t1=15.0)
add('charge', 'aura', '3224', 'bsb', 'Mât d’éolienne capté par micro de contact : bourdonnement de transformateur et vibration (réacteur).',
    ['aura', 'bourdonnement', 'reacteur', 'vibration', 'continu'], 'faible', t0=0.0, t1=15.0)
add('charge', 'aura', '0032', 'bsb', 'Grosse ventilation : souffle grave et régulier (salle des machines, réacteur).',
    ['aura', 'souffle', 'reacteur', 'machine', 'continu'], 'faible')
add('charge', 'aura', '3598', 'bsb', 'Grosse ventilation : souffle puissant et grave, continu.', ['aura', 'souffle', 'machine', 'continu'],
    'faible', t0=10.0, t1=25.0)
add('charge', 'aura', '1032', 'bsb', 'Extracteur d’air : ronronnement électrique régulier.', ['aura', 'ronronnement', 'machine', 'continu'],
    'faible', t0=0.0, t1=15.0)

# ================================ VERRE ================================
for i, d in [('0148', 'Verre qui explose au sol : éclatement brillant et violent.'),
             ('0387', 'Miroir épais (1 cm) brisé par un objet lourd : grosse vitre qui éclate et s’effondre.'),
             ('1591', 'Coupe de champagne qui éclate sur un sol dur.'),
             ('1121', 'Boule de Noël en verre qui tombe et se brise.'),
             ('1122', 'Boule de Noël en verre qui se brise en éclats fins.'),
             ('1123', 'Boule de Noël en verre qui se brise : éclats fins et aigus.')]:
    add('verre', 'verre_brise', i, 'bsb', d, ['verre', 'brise', 'eclats', 'cassure'], 'forte' if i in ('0148', '0387') else 'moyenne',
        ev=0 if i == '0148' else None, tail=0.6,
        rejet='fiche BigSoundBank : « The sound saturates slightly » (son saturé)' if i == '0148' else None)
for k in range(4):
    add('verre', 'verre_brise', '0771', 'bsb', 'Verre brisé (bruitage cinéma) : vitre qui casse et éclats qui tombent.',
        ['verre', 'brise', 'vitre', 'eclats'], 'moyenne', ev=k, gap=0.3, tail=0.8)
for f in ['glass_breaking_01', 'glass_breaking_03', 'glass_breaking_04', 'glass_breaking_06']:
    add('verre', 'verre_brise', R75 + f + '.ogg', 'rd_75', 'Objet en verre qui se brise : éclatement net.', ['verre', 'brise', 'eclats'],
        'moyenne')
add('verre', 'verre_brise', R + '/oga_breaking-bottle/Bottle Break.wav', 'spooky_bottle', 'Bouteille en verre fracassée.',
    ['verre', 'bouteille', 'brise', 'fracas'], 'moyenne')
for i in ['2040', '2042', '2043', '2044']:
    add('verre', 'ampoule_eclate', i, 'bsb', 'Ampoule en verre qui éclate : « pop » de verre fin (court-circuit, surcharge).',
        ['verre', 'ampoule', 'eclate', 'pop', 'surcharge'], 'moyenne')
for f in ['glass_falling_01', 'glass_falling_02', 'glass_falling_03', 'glass_falling_04']:
    add('verre', 'eclats_retombent', R75 + f + '.ogg', 'rd_75', 'Morceaux de verre qui tombent et tintent au sol.',
        ['verre', 'eclats', 'retombee', 'tintement'], 'faible')
for k in [5, 13, 22]:
    add('verre', 'verre_fracas', '0649', 'bsb', 'Bouteilles jetées dans un conteneur à verre : fracas de verre qui se brise en tas.',
        ['verre', 'fracas', 'bouteilles', 'brise'], 'forte', ev=k, gap=0.3, tail=0.8)

# ================================ MÉTAL ================================
for i in ['1771', '1773', '1775', '1777']:
    add('metal', 'metal_fracas', i, 'bsb', 'Barre en tôle d’acier qui tombe au sol : fracas métallique qui résonne.',
        ['metal', 'fracas', 'chute', 'resonance'], 'forte')
for f in ['metal_falling_01', 'metal_falling_02', 'metal_falling_03', 'metal_falling_04', 'metal_falling_05']:
    add('metal', 'metal_fracas', R75 + f + '.ogg', 'rd_75', 'Objet métallique qui tombe et rebondit : fracas de métal.',
        ['metal', 'fracas', 'chute'], 'moyenne')
for f in ['metal_sheet_01', 'metal_sheet_03', 'metal_sheet_05']:
    add('metal', 'tole', R100 + f + '.ogg', 'rd_100', 'Tôle de métal secouée / frappée : grondement métallique qui ondule.',
        ['metal', 'tole', 'ondulation', 'grondement'], 'moyenne')
for k in [0, 2]:
    add('metal', 'metal_ecrase', '0118', 'bsb', 'Canette écrasée sous le pied : métal qui se froisse et se plie.',
        ['metal', 'ecrase', 'froisse', 'plie'], 'moyenne', ev=k, gap=0.3, tail=0.3)
for a, b in [(0.0, 2.3), (12.2, 14.6), (40.1, 43.4)]:
    add('metal', 'metal_tordu', '0616', 'bsb', 'Porte métallique qui grince fort : métal qui se tord et gémit sous l’effort.',
        ['metal', 'grincement', 'tordu', 'tension'], 'moyenne', t0=a, t1=b)
add('metal', 'metal_tordu', '0303', 'bsb', 'Grille métallique qui grince : crissement de métal court.', ['metal', 'grincement', 'court'],
    'faible')
for a, b in [(3.4, 5.7), (5.8, 11.6)]:
    add('metal', 'metal_racle', WS + 'dragging metal.wav', 'workshop', 'Pièce de métal traînée sur le sol : raclement qui crisse (métal qui se déchire).',
        ['metal', 'raclement', 'dechire', 'crissement'], 'moyenne', t0=a, t1=b)
for a, b in [(3.1, 6.6), (27.7, 35.0)]:
    add('metal', 'metal_decoupe', '1118', 'bsb', 'Disqueuse qui découpe une tôle d’acier de 8 mm : hurlement métallique et gerbes (métal déchiré).',
        ['metal', 'decoupe', 'dechire', 'hurlement', 'etincelles'], 'forte', t0=a, t1=b)
add('metal', 'metal_fracas', WS + 'loud clatter.wav', 'workshop', 'Outils métalliques qui dégringolent : fracas de ferraille.',
    ['metal', 'fracas', 'ferraille', 'chute'], 'moyenne')

# ================================ TÉLÉPORTATION / MAGIE ================================
for i in ['2961', '2962']:
    add('teleportation', 'teleport_whoosh', i, 'bsb', 'Fouet complet : whoosh rapide terminé par un claquement sec (apparition éclair).',
        ['teleportation', 'whoosh', 'claquement', 'apparition', 'rapide'], 'moyenne')
for i in ['2891', '2892', '2893', '2894']:
    add('teleportation', 'teleport_envol', i, 'bsb',
        'Envol d’oiseau bruité (battements d’ailes) : froissement d’air rapide qui s’éloigne (disparition, départ éclair).',
        ['teleportation', 'disparition', 'envol', 'froissement', 'whoosh'], 'moyenne')
add('teleportation', 'teleport_envol', '0840', 'bsb', 'Pigeon qui s’envole d’une branche : battements d’ailes rapides (départ soudain).',
    ['teleportation', 'disparition', 'envol', 'ailes'], 'faible')
for i in ['2949', '2950']:
    add('teleportation', 'apparition_claque', i, 'bsb', 'Claquement de fouet : « clac » sec et supersonique (apparition instantanée).',
        ['teleportation', 'apparition', 'claquement', 'sec'], 'forte', tail=0.6)
for k in [0, 1]:
    add('teleportation', 'disparition_pop', '0551', 'bsb', 'Ballon qui éclate : « pop » sec (disparition comique).',
        ['teleportation', 'disparition', 'pop', 'comique'], 'moyenne', ev=k, tail=0.3)
add('teleportation', 'disparition_pop', '0648', 'bsb', 'Bouchon de champagne qui saute : « pop » et petit souffle de gaz.',
    ['teleportation', 'disparition', 'pop', 'souffle'], 'moyenne')
for k in [0, 2]:
    add('teleportation', 'disparition_pop', '1262', 'bsb', 'Ventouse qu’on décolle d’une vitre : « plop » d’air.',
        ['teleportation', 'disparition', 'pop', 'plop'], 'faible', ev=k, tail=0.3)
for i in ['2079', '2080', '2081', '2087', '2088', '2089']:
    add('teleportation', 'magie_scintille', i, 'bsb', 'Carillon de petites tiges métalliques : scintillement cristallin (magie, apparition, étoiles).',
        ['magie', 'scintillement', 'carillon', 'cristallin', 'apparition'], 'faible')
add('teleportation', 'magie_scintille', '0040', 'bsb', 'Carillon d’attrape-rêves : cascade de tintements (sort magique).',
    ['magie', 'scintillement', 'carillon', 'cascade'], 'faible')
add('teleportation', 'magie_scintille', '0038', 'bsb', 'Sculpture de petits coquillages qui s’entrechoquent : cliquetis doux et étrange.',
    ['magie', 'cliquetis', 'etrange', 'doux'], 'faible')
add('teleportation', 'magie_etincelles', '1278', 'bsb', 'Bougie magique (cierge merveilleux) qui crépite : pétillement d’étincelles.',
    ['magie', 'etincelles', 'petillement', 'continu'], 'faible', t0=5.0, t1=13.0)
add('teleportation', 'magie_etincelles', '1279', 'bsb', 'Cierge merveilleux qui brûle : pétillement vif d’étincelles.',
    ['magie', 'etincelles', 'petillement', 'continu'], 'faible', t0=10.0, t1=18.0)
for i in ['1110', '2553']:
    add('teleportation', 'magie_resonance', i, 'bsb', 'Bol tibétain frappé : tintement grave qui résonne longtemps (sceau magique, énergie mystique).',
        ['magie', 'resonance', 'mystique', 'bol', 'aura'], 'faible', t0=0.0, t1=12.0)


# ============================================================================================
# AJOUTS — passe de vérification et de complément (1er déc. 2026)
# (sources : _raw/bsb déjà présent, + packs OpenGameArt dont la licence a été revérifiée sur la page)
# ============================================================================================
GQD = (R + '/oga_free-cinematic-sound-effects/x_gregor_quendel_-_free_cinematic_sound_effects_-_mp3/'
       'Gregor Quendel - Designed Series - Free Downloads/')
GQ_ROCKS = GQD + 'Gregor Quendel - Designed Rocks - Free Sounds/Gregor Quendel - Designed Rocks - '
GQT = R + '/oga_thunder-lightning-ambience-field-recording/gregor_quendel_-_free_thunder_ambience_-_mp3_0.mp3'
LEG = R + '/oga_fire-staff-sound-effects/x_fire_staff/LEGIT Audio_FIRE STAFF - FREE/Wavs/LEGIT_FIR_Fire_Staff '
RD1 = R + '/oga_100-cc0-sfx/x_100-CC0-SFX/'
RD2 = R + '/oga_100-cc0-sfx-2/x_sfx_100_v2/sfx100v2_'
THI = R + '/oga_battle-at-sea/'
NOTE_GQ_ROCKS = ('design sonore de Gregor Quendel (série « Designed Rocks ») ; spectrogramme vérifié : chocs de pierres '
                 'irréguliers, ni raie tonale ni oscillateur')
NOTE_LEGIT = ('design sonore de LEGIT Audio (bâton enflammé) ; spectrogramme vérifié : souffle de flamme et crépitements '
              'organiques, ni raie tonale ni oscillateur')
NOTE_THIM = ('montage sonore de Thimras (OpenGameArt Winter Jam) ; spectrogramme vérifié : débris, craquements et explosions '
             'aux textures naturelles, ni raie tonale ni balayage')

# ---- explosions : salves de détonations (remplacent les pétards 1137-1140, saturés) ----
for t in [157.0, 185.4, 215.55]:
    add('explosions', 'salve_detonations', '0826', 'bsb',
        'Mascletà de Valence : salve de détonations très puissantes et rapprochées (rafale de pétards), écho entre les immeubles.',
        ['explosion', 'salve', 'rafale', 'detonation', 'ville', 'echo'], 'forte', t0=t - 0.05, t1=t + 1.3)
for t in [40.15, 90.7, 108.0]:
    add('explosions', 'salve_detonations', '0831', 'bsb',
        'Feu d’artifice en ville : salve de bombes qui éclatent coup sur coup, crépitements et écho.',
        ['explosion', 'salve', 'rafale', 'feu_artifice', 'echo'], 'forte', t0=t - 0.05, t1=t + 1.6)
for t in [1.30, 48.05, 64.45]:
    add('explosions', 'salve_lointaine', '2672', 'bsb',
        'Feu d’artifice tiré dans une vallée de montagne, entendu de loin : quelques détonations qui se suivent et leur écho.',
        ['explosion', 'lointaine', 'salve', 'echo', 'vallee', 'distance'], 'moyenne', t0=t - 0.05, t1=t + 1.8)
add('explosions', 'explosion_petite', RD1 + 'explosion.ogg', 'rd_sfx1',
    'Petite explosion enregistrée (téléphone) : « boum » bref et sale, avec le bruit de fond du lieu.',
    ['explosion', 'petite', 'courte', 'boum'], 'moyenne')
add('explosions', 'explosion_debris', THI + 'cannon_hit_1.ogg', 'thimras',
    'Boulet qui frappe un navire et fait éclater le pont : explosion, bois qui vole en éclats, débris qui retombent.',
    ['explosion', 'debris', 'bois', 'eclats', 'impact'], 'forte', note=NOTE_THIM)
add('explosions', 'explosions_en_chaine', THI + 'ship_destroyed_1.ogg', 'thimras',
    'Navire qui saute : plusieurs explosions qui s’enchaînent, craquements de bois et débris, incendie.',
    ['explosion', 'en_chaine', 'debris', 'destruction', 'incendie'], 'forte', t0=0.0, t1=8.7, note=NOTE_THIM)

# ---- béton / pierre qui s'effondre ----
for a, b in [(0.0, 4.75), (4.8, 8.1), (8.1, 13.5), (13.5, 21.0)]:
    add('debris', 'effondrement_beton', GQ_ROCKS + 'Sequences 02.mp3', 'gq_rocks',
        'Blocs de pierre / béton qui s’effondrent, s’entrechoquent et roulent (pan de mur qui tombe, éboulement).',
        ['effondrement', 'beton', 'pierre', 'eboulement', 'gravats'], 'forte', t0=a, t1=b, note=NOTE_GQ_ROCKS)
for a, b in [(0.3, 4.9), (9.1, 13.2), (13.2, 17.95)]:
    add('debris', 'effondrement_beton', GQ_ROCKS + 'Sequences 24.mp3', 'gq_rocks',
        'Grosses pierres qui cèdent et dégringolent : effondrement lourd, gravats qui roulent.',
        ['effondrement', 'beton', 'pierre', 'eboulement', 'lourd'], 'forte', t0=a, t1=b, note=NOTE_GQ_ROCKS)
add('debris', 'impact_mur_pierre', THI + 'cannon_hit_wall_no_splash.ogg', 'thimras',
    'Boulet qui s’écrase dans un mur de pierre : impact sourd, maçonnerie qui éclate et s’effrite.',
    ['impact', 'mur', 'pierre', 'effrite', 'beton', 'debris'], 'forte', note=NOTE_THIM)
for a, b in [(98.0, 106.0)]:
    add('debris', 'effondrement', '1449', 'bsb',
        'Benne qui déverse des rondins : écroulement massif, bois qui roule et s’entasse (effondrement de structure).',
        ['effondrement', 'fracas', 'bois', 'ecroulement'], 'forte', t0=a, t1=b)

# ---- grondements : fenêtres non encore exploitées des prises au micro de contact (remplacent les extraits saturés) ----
add('grondements', 'tremblement', '2753', 'bsb',
    'Micro de contact (Geofón) sur un lampadaire au passage d’un camion : le grondement enfle, culmine et fait tout vibrer '
    '(tremblement de terre, onde de choc qui traverse le sol).',
    ['tremblement', 'seisme', 'grondement', 'vibration', 'onde_de_choc'], 'forte', t0=8.0, t1=18.0)
for a, b in [(108.0, 118.0), (127.0, 137.0)]:
    add('grondements', 'grondement_sol', '2752', 'bsb',
        'Micro de contact (Geofón) : grondement sourd transmis par le sol qui monte jusqu’à une vibration forte.',
        ['grondement', 'seisme', 'vibration', 'grave', 'enfle'], 'moyenne', t0=a, t1=b)

# ---- vent : souffles de propulseurs ----
add('vent', 'souffle_propulseur', RD2 + 'air_01.ogg', 'rd_sfx2',
    'Flux d’air puissant et continu enregistré : souffle de propulseur / réacteur dorsal allumé.',
    ['souffle', 'propulseur', 'air', 'continu', 'puissant'], 'moyenne', cont=True)
add('vent', 'souffle_propulseur', RD2 + 'air_02.ogg', 'rd_sfx2',
    'Jet d’air d’une seconde : poussée brève de propulseur (décollage, correction de trajectoire).',
    ['souffle', 'propulseur', 'air', 'jet', 'bref'], 'moyenne')
add('vent', 'souffle_bref', RD2 + 'air_03.ogg', 'rd_sfx2', 'Bouffée d’air très courte : « pfft » de propulseur ou de dash.',
    ['souffle', 'air', 'bref', 'propulseur', 'dash'], 'faible')

# ---- feu (LEGIT Audio, bâton enflammé) ----
for n in [1, 3]:
    add('feu', 'boule_de_feu', LEG + f'{n}-Audio.wav', 'legit_fire',
        'Flamme qui s’embrase d’un coup : « vwoumf » puis souffle qui s’éteint (boule de feu lancée).',
        ['feu', 'boule_de_feu', 'embrasement', 'souffle'], 'forte', note=NOTE_LEGIT)
for n in [6, 7, 11]:
    add('feu', 'jet_de_flammes', LEG + f'{n}-Audio.wav', 'legit_fire', 'Jet de flammes bref et violent qui part puis retombe.',
        ['feu', 'jet', 'flamme', 'bref', 'attaque'], 'forte', note=NOTE_LEGIT)
for n in [13, 14]:
    add('feu', 'moulinet_flammes', LEG + f'{n}-Audio.wav', 'legit_fire',
        'Bâton enflammé qu’on fait tournoyer : deux ou trois « vwoosh » de flammes qui passent (tourbillon de feu).',
        ['feu', 'souffle', 'tourbillon', 'whoosh', 'tornade'], 'moyenne', note=NOTE_LEGIT)
for n in [17, 19, 20]:
    add('feu', 'souffle_flamme', LEG + f'{n}-Audio.wav', 'legit_fire', 'Souffle de flamme nourri d’une à deux secondes.',
        ['feu', 'souffle', 'flamme', 'whoosh'], 'moyenne', note=NOTE_LEGIT, cont=False)
add('feu', 'jet_de_flammes_continu', LEG + '4-Audio.wav', 'legit_fire', 'Flamme puissante entretenue pendant quatre secondes (lance-flammes).',
    ['feu', 'jet', 'flamme', 'continu', 'lance_flammes'], 'forte', note=NOTE_LEGIT, cont=True)
add('feu', 'brasier', LEG + '22-Audio.wav', 'legit_fire', 'Grand feu qui ronfle avec des crépitements (se boucle).',
    ['feu', 'brasier', 'crepitement', 'continu'], 'moyenne', t0=0.0, t1=10.0, note=NOTE_LEGIT)
add('feu', 'crepitement', LEG + '23-Audio.wav', 'legit_fire', 'Braises qui crépitent et claquent par moments (fond calme).',
    ['feu', 'crepitement', 'braises', 'continu'], 'faible', t0=0.0, t1=10.0, note=NOTE_LEGIT)

# ---- foudre : enregistrement de terrain d'un orage (Gregor Quendel) ----
GQT_ITEMS = [((642.6, 655.6), 'tonnerre_proche', 'Foudre toute proche : claquement énorme, roulement, puis second coup.', 'forte'),
             ((611.1, 625.6), 'tonnerre_proche', 'Coup de foudre proche : craquement puissant puis long roulement et réplique.', 'forte'),
             ((134.9, 146.9), 'tonnerre_long', 'Coup de tonnerre puis long roulement qui s’éloigne.', 'forte'),
             ((537.4, 545.9), 'tonnerre', 'Tonnerre en deux temps : premier coup puis second craquement.', 'forte'),
             ((295.9, 305.9), 'tonnerre', 'Coup de tonnerre sec et grondement court.', 'forte'),
             ((172.9, 178.9), 'tonnerre', 'Craquement de tonnerre et grondement.', 'moyenne'),
             ((595.6, 600.9), 'tonnerre_court', 'Coup de tonnerre bref.', 'moyenne'),
             ((484.6, 490.9), 'tonnerre', 'Grondement de tonnerre en deux vagues.', 'moyenne'),
             ((445.3, 451.9), 'tonnerre_lointain', 'Tonnerre lointain : grondement sourd qui monte et roule.', 'faible'),
             ((196.8, 201.0), 'tonnerre_lointain', 'Roulement de tonnerre lointain, sourd.', 'faible'),
             ((245.4, 250.0), 'tonnerre_lointain', 'Grondement lointain d’orage.', 'faible')]
for (a, b), pref, d, inten in GQT_ITEMS:
    add('foudre', pref, GQT, 'gq_thunder', d + ' (enregistrement de terrain, orage de printemps)',
        ['foudre', 'tonnerre', 'orage', 'grondement'] + (['proche'] if 'proche' in pref else ['lointain'] if 'lointain' in pref else []),
        inten, t0=a, t1=b)

# ---- électricité ----
add('electricite', 'bourdonnement_ht', '0467', 'bsb', 'Petit transformateur électrique : bourdonnement grave et régulier.',
    ['electricite', 'bourdonnement', 'transformateur', 'continu', 'aura'], 'faible', t0=0.5, t1=10.5)

# ---- charge / aura ----

# ---- verre / glace ----
add('verre', 'vitre_brisee', R + '/oga_glass-break/glass_breaking.wav', 'till_glass',
    'Vitre qui vole en éclats : fracas de verre dense puis éclats qui tintent.', ['verre', 'vitre', 'brise', 'eclats', 'fracas'],
    'forte')
for f in ['glass_02', 'glass_03']:
    add('verre', 'eclats_retombent', RD2 + f + '.ogg', 'rd_sfx2', 'Éclats de verre qui s’entrechoquent et retombent.',
        ['verre', 'eclats', 'retombee', 'tintement'], 'faible')
for f in ['LedasLuzta33', 'LedasLuzta4', 'LedasLuzta5']:
    add('verre', 'glace_brisee', R + f'/oga_ice-breakingshattering/x_IceShatters_0/IceShatters/{f}.ogg', 'ignasd_ice',
        'Bloc de glace qui éclate : craquement cristallin et morceaux qui volent (glace / cristal brisé).',
        ['glace', 'brise', 'eclats', 'cristal', 'verre'], 'moyenne')
for i in ['2205', '2207']:
    add('verre', 'glace_craque', i, 'bsb', 'Bloc de glace écrasé : série de craquements secs (glace qui se fissure).',
        ['glace', 'craque', 'fissure', 'cristal'], 'faible')
add('verre', 'ampoule_eclate', '2039', 'bsb', 'Ampoule en verre qui éclate : « pop » de verre fin (court-circuit, surcharge).',
    ['verre', 'ampoule', 'eclate', 'pop', 'surcharge'], 'moyenne')

# ---- métal ----
for i in ['0322', '0323']:
    for k in [0, 1]:
        add('metal', 'metal_crissement', i, 'bsb', 'Métal frotté contre du métal : crissement aigu et strident (métal qui cède, qui se tord).',
            ['metal', 'crissement', 'grincement', 'tension', 'strident'], 'moyenne', ev=k, gap=0.12, tail=0.15)
add('metal', 'metal_impact_lourd', GQD + 'Gregor Quendel - Designed Mecha - Free Sounds/Gregor Quendel - Designed Mecha - Elements - Impact 01.mp3',
    'gq_mecha', 'Impact métallique lourd : carcasse qui s’écrase, cliquetis et vibrations de tôle.',
    ['metal', 'impact', 'lourd', 'carcasse', 'robot'], 'forte',
    note='design sonore de Gregor Quendel (série « Designed Mecha ») ; spectrogramme vérifié : chocs métalliques et texture bruitée')
add('metal', 'dechirure', GQD + 'Gregor Quendel - Designed Plastic - Free Sounds/Gregor Quendel - Designed Plastic - Elements - Ripping 03.mp3',
    'gq_plastic', 'Matière rigide qui se déchire en craquant (plastique dur) : utilisable pour une tôle / carcasse qui se déchire.',
    ['dechirure', 'arrache', 'craquement', 'metal', 'tole'], 'moyenne',
    note='design sonore de Gregor Quendel (série « Designed Plastic ») : déchirure de plastique, pas de métal')
add('metal', 'metal_impact_resonant', THI + 'cannon_hit_cannon_1.ogg', 'thimras',
    'Boulet qui frappe un canon en fonte : choc métallique énorme qui résonne et vibre.',
    ['metal', 'impact', 'resonance', 'fonte', 'clang'], 'forte', note=NOTE_THIM)

# ---- téléportation / disparition ----
for f in ['plop_01', 'plop_02']:
    add('teleportation', 'disparition_pop', RD1 + f + '.ogg', 'rd_sfx1', 'Petit « plop » d’air enregistré (disparition comique, apparition).',
        ['teleportation', 'disparition', 'pop', 'plop', 'comique'], 'faible')
add('teleportation', 'disparition_pop', R + '/oga_dull-explosion/explosion_dull.flac', 'qubo_dull',
    'Boîte de pâte à pain qu’on ouvre : « pouf » sourd (disparition dans un nuage, mini-explosion comique).',
    ['teleportation', 'disparition', 'pop', 'sourd', 'comique'], 'faible')


# --------------------------------------------------------------------------------------------
# Traitement
# --------------------------------------------------------------------------------------------

def bounds(y, sr, it):
    """(début, fin) de l'extrait en échantillons, à la fréquence d'échantillonnage de la source."""
    mono = y.mean(axis=0)
    if it['t0'] is not None or it['t1'] is not None:
        a = 0 if it['t0'] is None else max(0, int(it['t0'] * sr))
        b = y.shape[1] if it['t1'] is None else min(y.shape[1], int(it['t1'] * sr))
        return a, b
    if it['ev'] is not None:
        evs = split_events(mono, sr, min_gap=it['gap'])
        s, e = evs[it['ev']]
        prev_end = evs[it['ev'] - 1][1] if it['ev'] > 0 else 0
        nxt = evs[it['ev'] + 1][0] if it['ev'] + 1 < len(evs) else len(mono)
        a = max(prev_end, s - int(0.03 * sr))
        b = max(e, min(nxt - int(0.01 * sr), e + int(it['tail'] * sr), len(mono)))
        return a, b
    return 0, y.shape[1]


CLIP_RUN, CLIP_COUNT = 8, 10
LOSSY = ('.ogg', '.mp3', '.m4a')


def clip_stats(seg):
    """Écrêtage numérique : paliers d'échantillons strictement identiques à >= 98 % de la crête de l'extrait.
    Renvoie (plus long palier, nombre de paliers de 3 échantillons ou plus)."""
    mx = np.abs(seg).max()
    worst, n = 0, 0
    if mx <= 0:
        return 0, 0
    for c in seg:
        same = np.concatenate([[False], np.diff(c) == 0]) & (np.abs(c) >= 0.98 * mx)
        d = np.diff(np.concatenate([[0], same.astype(int), [0]]))
        r = np.flatnonzero(d == -1) - np.flatnonzero(d == 1)
        if len(r):
            worst = max(worst, int(r.max()) + 1)
            n += int((r >= 2).sum())
    return worst, n


def saturation(seg, sr, src, cont):
    """Raison du rejet si l'extrait source est saturé, sinon None.
    1) paliers plats (sources sans perte) ; 2) sources compressées (ogg/mp3) : le décodage d'un signal écrêté AVANT
    compression dépasse nettement 0 dBFS, ou colle à la pleine échelle sur beaucoup d'échantillons ;
    3) son ponctuel dont la crête est atteinte à l'identique 20 fois ou plus = crête rabotée par un limiteur."""
    worst, n = clip_stats(seg)
    if worst >= CLIP_RUN or n >= CLIP_COUNT:
        return f'écrêtage dans la source (palier de {worst} échantillons, {n} paliers) : son saturé'
    a = np.abs(seg).max(axis=0)
    pk = float(a.max())
    if src.lower().endswith(LOSSY):
        nfs = int((a >= 0.999).sum())
        if pk > 1.04:
            return f'source compressée qui dépasse 0 dBFS au décodage (+{20 * np.log10(pk):.1f} dB) : écrêtée avant compression'
        if pk > 1.0 and nfs >= 20:
            return f'source compressée collée à la pleine échelle ({nfs} échantillons) : écrêtée'
    if not cont:
        idx = np.flatnonzero(a >= 0.98 * pk)
        cl = 1 + int((np.diff(idx) > 0.001 * sr).sum()) if len(idx) else 0
        if cl >= 20:
            return f'crête atteinte {cl} fois au même niveau (limiteur / écrêtage) : son écrasé'
    return None


def env_db(mono, sr, win=0.005):
    """RMS glissant (fenêtre centrée, bords complétés par du silence) en dB."""
    n = max(1, int(sr * win))
    c = np.cumsum(np.insert(np.pad(mono.astype(np.float64) ** 2, (n // 2, n - n // 2 - 1)), 0, 0))
    return 10 * np.log10((c[n:] - c[:-n]) / n + 1e-14)


def attack_trim(y, sr, thr_db=30.0, pre=0.004):
    """Coupe la tête : le son commence 4 ms avant d'atteindre -30 dB de son maximum (RMS 5 ms)."""
    env = env_db(y.mean(axis=0), sr)
    on = int(np.argmax(env > env.max() - thr_db))
    return y[:, max(0, on - int(pre * sr)):]


def onset_s(y, sr, thr_db=30.0):
    env = env_db(y.mean(axis=0), sr)
    return float(np.argmax(env > env.max() - thr_db)) / sr


def process(it, out_name):
    """Renvoie (mesures, None) si le fichier est écrit, (None, raison) si l'extrait est rejeté."""
    y, sr = load(it['src'])
    a, b = bounds(y, sr, it)
    seg = y[:, a:b]
    why = saturation(seg, sr, it['src'], it['cont'])
    if why:
        return None, why
    worst, nclip = clip_stats(seg)
    src_plateau = plateau_ratio(seg)
    if sr > SR:
        seg, sr = to48k(seg, sr)
    # fenêtre choisie à la main (t0/t1) : on garde la fin telle quelle ; sinon on enlève le silence de début/fin
    if it['t0'] is None and it['t1'] is None and not it['cont']:
        seg = trim(seg, sr, it['head_db'], it['tail_db'])
    if not it['cont']:
        seg = attack_trim(seg, sr)  # démarrage pile sur l'attaque
    if it['maxdur'] and seg.shape[1] > it['maxdur'] * sr:
        # queue trop longue (roulement de tonnerre…) : on coupe au point le plus calme des 3 dernières secondes autorisées
        env50 = envelope(seg.mean(axis=0), sr, win=0.05)
        lo, hi = int((it['maxdur'] - 3) * sr), int(it['maxdur'] * sr)
        seg = seg[:, :lo + int(np.argmin(env50[lo:hi]))]
    ch = seg.shape[0]
    if ch == 2:
        d = np.sqrt(np.mean((seg[0] - seg[1]) ** 2)) / (np.sqrt(np.mean(seg ** 2)) + 1e-12)
        if d < 0.1:  # fausse stéréo (deux canaux identiques) -> mono
            seg = seg.mean(axis=0, keepdims=True)
    elif ch > 2:
        seg = seg[:2]
    seg, _ = to48k(seg, sr)
    seg = fades(seg, SR)
    seg = seg * (PEAK / np.abs(seg).max())
    out = os.path.join(OUT, it['sub'], out_name)
    sf.write(out, seg.T.astype(np.float32), SR, subtype='PCM_16')
    z, zsr = sf.read(out, always_2d=True)
    zm = z.mean(axis=1).astype(np.float32)
    flat = float(np.median(librosa.feature.spectral_flatness(y=zm + 1e-9, n_fft=1024, hop_length=256)))
    return dict(dur=round(len(zm) / zsr, 3), peak_db=round(float(20 * np.log10(np.abs(z).max() + 1e-12)), 2),
                rms_db=round(float(20 * np.log10(np.sqrt(np.mean(zm.astype(np.float64) ** 2)) + 1e-12)), 1), ch=int(z.shape[1]),
                attaque_s=round(onset_s(z.T, zsr), 3), flat=round(flat, 4), tonal=round(float(tonal_ratio(zm)), 3),
                harmo=round(float(harmonic_regularity(zm, zsr)), 3), plateau_src=round(float(src_plateau), 5),
                ecretage_src=[worst, nclip]), None


def meta_of(it):
    P = dict(PACKS[it['pack']])
    if it['bsb']:
        m = BSB_META[f"{int(it['bsb']):04d}"]
        P['source'] = m['url']
        P['pack'] = f"BigSoundBank : « {m['title']} » (#{m['id']})"
        P['auteur'] = m['author']
    return P


def main():
    missing = [it['src'] for it in ITEMS if not os.path.exists(it['src']) and not it['rejet']]
    if missing:
        sys.exit('sources manquantes :\n' + '\n'.join(missing))
    subs = sorted({it['sub'] for it in ITEMS})
    for sub in subs:
        d = os.path.join(OUT, sub)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith('.wav') or f == 'catalog.json' or f == 'CREDITS.txt':
                    os.remove(os.path.join(d, f))
        os.makedirs(d, exist_ok=True)
    catalog, report, rejets, counters = [], [], [], {}
    for it in ITEMS:
        where = f"{it['sub']}/{it['prefix']} <- {os.path.relpath(it['src'], RAW)}" + (
            f" [{it['t0']}-{it['t1']} s]" if it['t0'] is not None else f" [événement {it['ev']}]" if it['ev'] is not None else '')
        if it['rejet']:
            rejets.append(dict(extrait=where, raison=it['rejet']))
            print(f'REJET  {where} : {it["rejet"]}', flush=True)
            continue
        key = (it['sub'], it['prefix'])
        name = f"{it['prefix']}_{counters.get(key, 0) + 1:02d}.wav"
        q, why = process(it, name)
        if q is None:
            rejets.append(dict(extrait=where, raison=why))
            print(f'REJET  {where} : {why}', flush=True)
            continue
        counters[key] = counters.get(key, 0) + 1
        P = meta_of(it)
        e = dict(fichier=f"puissance/{it['sub']}/{name}", categorie=f"puissance/{it['sub']}", tags=it['tags'],
                 description=it['desc'], duree_s=q['dur'], intensite=it['intensite'], source=P['source'], pack=P['pack'],
                 auteur=P['auteur'], licence=P['licence'], enregistrement_reel=it['reel'])
        if it['note']:
            e['note'] = it['note']
        catalog.append(e)
        report.append(dict(fichier=e['fichier'], src=os.path.relpath(it['src'], RAW), t0=it['t0'], t1=it['t1'], ev=it['ev'], **q))
        print(f"{e['fichier']:52s} {q['dur']:6.2f}s ch{q['ch']} pk{q['peak_db']:6.2f} rms{q['rms_db']:6.1f} att{q['attaque_s']:.3f} "
              f"flat{q['flat']:.3f} ton{q['tonal']:.2f} clip{q['ecretage_src']}", flush=True)
    json.dump(catalog, open(os.path.join(OUT, 'catalog.json'), 'w'), ensure_ascii=False, indent=1)
    for sub in subs:
        cat = [c for c in catalog if c['categorie'] == f'puissance/{sub}']
        json.dump(cat, open(os.path.join(OUT, sub, 'catalog.json'), 'w'), ensure_ascii=False, indent=1)
        write_credits(os.path.join(OUT, sub, 'CREDITS.txt'), cat, f'puissance/{sub}')
    write_credits(os.path.join(OUT, 'CREDITS.txt'), catalog, 'puissance (toutes sous-catégories)', rejets)
    json.dump(dict(fichiers=report, rejets=rejets), open(os.path.join(RAW, 'puissance_controle.json'), 'w'), indent=0,
              ensure_ascii=False)
    print(len(catalog), 'fichiers,', len(rejets), 'extraits rejetés')


def mention(cat):
    """Ligne de générique construite à partir des auteurs réellement utilisés."""
    groups = {}
    for c in cat:
        src = 'BigSoundBank.com' if 'bigsoundbank' in c['source'] else 'www.soundimage.org' if 'soundimage' in c['source'] \
            else 'OpenGameArt.org'
        lic = 'CC0' if c['licence'].startswith('CC0') else 'CC-BY' if c['licence'].startswith('CC-BY') else 'attribution'
        a = c['auteur'].split(' (')[0] if src != 'www.soundimage.org' else 'Eric Matyas'
        groups.setdefault((src, lic), set()).add(a)
    parts = [f"{', '.join(sorted(v, key=str.lower))} ({src}{', ' + lic if lic != 'attribution' else ''})"
             for (src, lic), v in sorted(groups.items())]
    return 'Bruitages : ' + ' ; '.join(parts)


def write_credits(path, cat, titre, rejets=None):
    by = {}
    for c in cat:
        k = (c['auteur'], c['pack'], c['source'], c['licence'])
        by.setdefault(k, []).append(os.path.basename(c['fichier']))
    lines = [f'CRÉDITS — bruitages {titre}', '',
             'Tous les fichiers sont de vrais enregistrements (ou du design sonore fait à partir d’enregistrements, voir « note »',
             'dans catalog.json), téléchargés puis seulement découpés / convertis (48 kHz 16 bits) / normalisés (crête -1 dBFS) /',
             'fondus 5-10 ms. Aucun son n’a été synthétisé. Licences : CC0, CC-BY 3.0/4.0, Soundimage (attribution).', '',
             'Mention à afficher au générique :', '« ' + mention(cat) + ' »', '']
    for (auteur, pack, source, licence), files in sorted(by.items()):
        lines += [f'- {pack}', f'  auteur : {auteur}', f'  licence : {licence}', f'  source : {source}',
                  f'  fichiers : {", ".join(sorted(files))}', '']
    if rejets:
        lines += ['', 'Extraits écartés au contrôle (non livrés) :']
        lines += [f'- {r["extrait"]} : {r["raison"]}' for r in rejets]
        lines += ['']
    open(path, 'w').write('\n'.join(lines))


if __name__ == '__main__':
    main()
