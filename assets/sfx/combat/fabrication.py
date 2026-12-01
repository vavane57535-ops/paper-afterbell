"""Fabrication de la banque de bruitages « combat » à partir des téléchargements bruts.

AUCUN son n'est généré ici : on lit des enregistrements téléchargés (assets/sfx/_raw/, non versionné)
et on ne fait que : découper un événement, enlever le silence de début/fin, fondu 5 ms (entrée) /
10 ms (sortie), passer en 48 kHz 16 bits (mono si la source est mono), normaliser la crête à -1 dBFS.

usage : python3 -I assets/sfx/combat/fabrication.py      (depuis la racine du dépôt)
Écrit assets/sfx/combat/<sous-dossier>/*.wav, catalog.json (global + un par sous-dossier) et CREDITS.txt.
"""
import os, sys, json, subprocess, shutil
import numpy as np
import soundfile as sf
import librosa

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RAW = os.path.join(ROOT, 'assets/sfx/_raw')
OUT = os.path.join(ROOT, 'assets/sfx/combat')
SR = 48000
PEAK = 10 ** (-1 / 20)

# --------------------------------------------------------------------------------------------
# Sources (licence vérifiée sur la page de chaque pack, décembre 2026)
# --------------------------------------------------------------------------------------------
OGA = 'https://opengameart.org/content/'
PACKS = {
    'bsb': dict(pack='BigSoundBank / La Sonothèque', auteur='Joseph Sardin', licence='CC0 1.0 (domaine public)'),
    'punch': dict(pack='Punch', auteur='qubodup (Iwan Gabovitch)', licence='CC0', source=OGA + 'punch'),
    'impact': dict(pack='Impact', auteur='qubodup (Iwan Gabovitch)', licence='CC0', source=OGA + 'impact'),
    'wet_body': dict(pack='40 wet towel club/pound/hit/attack sounds', auteur='qubodup (Iwan Gabovitch)',
                     licence='CC0', source=OGA + '40-wet-towel-clubpoundhitattack-sounds'),
    'wet_floor': dict(pack='12 wet towel hitting/falling/punching floor sounds', auteur='qubodup (Iwan Gabovitch)',
                      licence='CC0', source=OGA + '12-wet-towel-hittingfallingpunching-floor-sounds'),
    'thwack': dict(pack='Thwack Sounds', auteur='Jordan Irwin (AntumDeluge)', licence='CC0', source=OGA + 'thwack-sounds'),
    'starninjas_imp': dict(pack='10 Impact/Shield Blocks', auteur='StarNinjas', licence='CC0',
                           source=OGA + '10-impactshield-blocks'),
    'dklon_body': dict(pack='Body Hitting Ground', auteur='dklon', licence='CC-BY 3.0', source=OGA + 'body-hitting-ground'),
    'dklon_foley': dict(pack='Super Foley Pack', auteur='dklon', licence='CC-BY 3.0', source=OGA + 'super-foley-pack'),
    'cgeffex': dict(pack="Punch, slap, n' kick", auteur='CGEffex (enregistrement, freesound #98341), adapté par congusbongus',
                    licence='CC-BY 3.0', source=OGA + 'punch-slap-n-kick'),
    'rubberduck': dict(pack='75 CC0 breaking / falling / hit sfx', auteur='rubberduck', licence='CC0',
                       source=OGA + '75-cc0-breaking-falling-hit-sfx'),
    'rubberduck100': dict(pack='100 CC0 metal and wood SFX', auteur='rubberduck', licence='CC0',
                          source=OGA + '100-cc0-metal-and-wood-sfx'),
    'castiron': dict(pack='33 metal clang sounds from cast iron pans', auteur='bart (Bart Kelsey)', licence='CC0',
                     source=OGA + '33-metal-clang-sounds-cast-iron-pans'),
    'bartclang': dict(pack='Metal clang sounds', auteur='bart (Bart Kelsey)', licence='CC0', source=OGA + 'metal-clang-sounds'),
    'bmaczero': dict(pack='Metal Impact Sounds', auteur='BMacZero (Brian MacIntosh)', licence='CC0',
                     source=OGA + 'metal-impact-sounds'),
    'ogrebane2': dict(pack='Wood and Metal Sound Effects: Volume 2', auteur='Ogrebane (artisticdude)', licence='CC0',
                      source=OGA + 'wood-and-metal-sound-effects-volume-2'),
    'blacklodge': dict(pack='27 Metal Audio Samples (SFX)', auteur='blacklodgegames', licence='CC0',
                       source=OGA + '27-metal-audio-samples-sfx'),
    'med_imp': dict(pack='Medieval sound effects - Weapon impacts',
                    auteur='Still North Media (Ben Jaszczak et Brian Nelson), publié par MedicineStorm', licence='CC0',
                    source=OGA + 'medieval-sound-effects-weapon-impacts'),
    'med_tex': dict(pack='Medieval sound effects - Weapon Textures',
                    auteur='Still North Media (Ben Jaszczak et Brian Nelson), publié par MedicineStorm', licence='CC0',
                    source=OGA + 'medieval-sound-effects-weapon-textures'),
    'bamboo': dict(pack='Swish - bamboo stick weapon swhoshes', auteur='qubodup (Iwan Gabovitch)', licence='CC0',
                   source=OGA + 'swish-bamboo-stick-weapon-swhoshes'),
    'vinrax_cloth': dict(pack='Cloth swing sounds', auteur='Vinrax', licence='CC-BY 3.0', source=OGA + 'cloth-swing-sounds'),
    'jumpland': dict(pack='Jump Landing Sound', auteur='MentalSanityOff (freesound #148796), publié par qubodup',
                     licence='CC0', source=OGA + 'jump-landing-sound'),
    'fantozzi': dict(pack="Fantozzi's Footsteps (Grass/Sand & Stone)", auteur='Fantozzi (freesound), découpé par qubodup',
                     licence='CC0', source=OGA + 'fantozzis-footsteps-grasssand-stone'),
    'tinyworlds': dict(pack='Different steps on wood, stone, leaves, gravel and mud', auteur='TinyWorlds', licence='CC0',
                       source=OGA + 'different-steps-on-wood-stone-leaves-gravel-and-mud'),
    'spooky_rock': dict(pack='Falling Rock', auteur='spookymodem', licence='CC-BY 3.0', source=OGA + 'falling-rock'),
    'spooky_pick': dict(pack='Mining Pick', auteur='spookymodem', licence='CC-BY 3.0', source=OGA + 'mining-pick'),
    'spooky_thud': dict(pack='Thud Underfoot', auteur='spookymodem', licence='CC-BY 3.0', source=OGA + 'thud-underfoot'),
    'cavein': dict(pack='Cave In', auteur='StarNinjas', licence='CC0', source=OGA + 'cave-in'),
    'deepbreak': dict(pack='Deep Bone Crack/Break SFX', auteur='Zane Little Music', licence='CC0',
                      source=OGA + 'deep-bone-crackbreak-sfx'),
    'scrapes': dict(pack='Scrapes', auteur='Jordan Irwin (AntumDeluge)', licence='CC0', source=OGA + 'scrapes'),
    'owlish': dict(pack='Sound Effects Pack', auteur='OwlishMedia', licence='CC0', source=OGA + 'sound-effects-pack'),
    'yofrankie': dict(pack='Bone, Fall, Ledge Climbing, Impact (Yo Frankie!)',
                      auteur='Yo Frankie! (Blender Foundation), publié par Lamoot', licence='CC-BY 3.0',
                      source=OGA + 'bone-fall-ledge-climbing-impact-yo-frankie'),
    'soundimage': dict(pack='Soundimage.org – SFX Combat (Metal Clanks)', auteur='Eric Matyas (www.soundimage.org)',
                       licence='Soundimage : libre avec attribution obligatoire (« Sound effects: Eric Matyas, www.soundimage.org »)',
                       source='https://soundimage.org/sfx-combat/'),
}
BSB_META = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_sources_bsb.json')))

# --------------------------------------------------------------------------------------------
# Outils (lecture, détection d'événements, découpe)
# --------------------------------------------------------------------------------------------

def load(path):
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                         'stream=sample_rate,channels', '-of', 'csv=p=0', path], capture_output=True, text=True)
    sr, ch = [int(x) for x in pr.stdout.strip().split(',')[:2]]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-acodec', 'pcm_f32le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).T.copy(), sr


def envelope(mono, sr, win=0.005):
    n = max(1, int(sr * win))
    pad = np.pad(mono.astype(np.float64) ** 2, (n // 2, n - n // 2 - 1), mode='edge')
    c = np.cumsum(np.insert(pad, 0, 0))
    return 10 * np.log10((c[n:] - c[:-n]) / n + 1e-14)


def floor_of(env):
    gpk = env.max()
    nz = env[env > -120]
    return max(np.percentile(nz, 10) if len(nz) else -120, gpk - 65)


def split_events(mono, sr, min_gap=0.12, drop=40.0, rise=15.0, min_len=0.03):
    """Événements = zones où l'enveloppe dépasse le fond + 15 dB (et pic global - 40 dB) ; fusion si écart < 120 ms ;
    chaque événement va jusqu'à ce que l'enveloppe retombe (pic - 40 dB / fond + 4 dB). Renvoie des indices d'échantillons."""
    env = envelope(mono, sr)
    gpk = env.max()
    floor = floor_of(env)
    above = env > max(floor + rise, gpk - 40)
    ev, i, N = [], 0, len(env)
    while i < N:
        if not above[i]:
            i += 1; continue
        s = i
        while i < N and above[i]:
            i += 1
        ev.append([s, i])
    merged = []
    for s, e in ev:
        if merged and (s - merged[-1][1]) / sr < min_gap:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    out = []
    for k, (s, e) in enumerate(merged):
        pk = env[s:e].max()
        stop = max(pk - drop, floor + 4, gpk - 62)
        nxt = merged[k + 1][0] if k + 1 < len(merged) else N
        j = e
        while j < nxt and env[j] > stop:
            j += 1
        b = s
        lim = max(0, s - int(0.02 * sr))
        while b > lim and env[b] > floor + 3:
            b -= 1
        if (j - b) / sr >= min_len:
            out.append((b, j))
    return out


def extract(y, sr, ev_index=None, t0=None, t1=None):
    """Renvoie la portion utile : un événement (avec sa queue jusqu'au bruit de fond) ou [t0, t1]."""
    mono = y.mean(axis=0)
    if ev_index is not None:
        evs = split_events(mono, sr)
        s, e = evs[ev_index]
        prev_end = evs[ev_index - 1][1] if ev_index > 0 else 0
        nxt = evs[ev_index + 1][0] if ev_index + 1 < len(evs) else len(mono)
        a = max(prev_end, s - int(0.03 * sr))
        # queue : jusqu'à 0,4 s après la fin détectée (sans empiéter sur l'événement suivant)
        b = max(e, min(nxt - int(0.01 * sr), e + int(0.4 * sr), len(mono)))
        return y[:, a:b]
    if t0 is not None or t1 is not None:
        a = 0 if t0 is None else int(t0 * sr)
        b = y.shape[1] if t1 is None else int(t1 * sr)
        return y[:, a:b]
    # fichier entier : du premier au dernier événement fort (pic à moins de 35 dB du maximum), + 0,4 s de queue ;
    # les petits bruits parasites isolés en fin de fichier sont laissés de côté
    evs = split_events(mono, sr)
    env = envelope(mono, sr)
    gpk = env.max()
    keep = [(s, e) for s, e in evs if env[s:e].max() >= gpk - 35]
    a = max(0, keep[0][0] - int(0.03 * sr))
    b = min(len(mono), keep[-1][1] + int(0.4 * sr))
    return y[:, a:b]


def trim(y, sr, head_db=45, tail_db=55, tight=False, continu=False):
    env = envelope(y.mean(axis=0), sr)
    pk, floor = env.max(), floor_of(env)
    if continu:  # son continu (raclement, éboulement) : on garde jusqu'à l'extinction naturelle
        floor = pk - 70
    on = np.nonzero(env > max(pk - head_db, floor + 8))[0]
    if tight:
        # sons d'impact : le bruit de fond / le petit frottement avant le coup est enlevé, le fichier commence
        # 8 ms avant l'attaque (premier passage à pic - 20 dB) pour que le coup tombe pile sur l'image d'impact
        env2 = envelope(y.mean(axis=0), sr, win=0.002)
        att = int(np.argmax(env2 > env2.max() - 20)) - int(0.008 * sr)
        on = on[on >= att] if (on >= att).any() else on
    # fin : enveloppe lissée sur 50 ms (les fluctuations du bruit de fond ne prolongent pas la queue)
    env50 = envelope(y.mean(axis=0), sr, win=0.05)
    pk50, floor50 = env50.max(), (env50.max() - 70 if continu else floor_of(env50))
    off = np.nonzero(env50 > max(pk50 - tail_db, floor50 + 6))[0]
    a = max(0, on[0] - int(0.005 * sr))
    b = min(y.shape[1], off[-1] + int(0.02 * sr))
    return y[:, a:b]


def fades(y, sr, fin=0.005, fout=0.010):
    y = y.copy()
    ni, no = min(int(fin * sr), y.shape[1] // 4), min(int(fout * sr), y.shape[1] // 4)
    if ni > 1:
        y[:, :ni] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, ni))
    if no > 1:
        y[:, -no:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, no))
    return y


def plateau_ratio(y):
    """Part d'échantillons collés à la crête (signe d'écrêtage dans la source)."""
    a = np.abs(y).max(axis=0)
    pk = a.max()
    if pk <= 0:
        return 0.0
    hot = a >= 0.995 * pk
    runs = np.diff(np.flatnonzero(np.diff(np.concatenate([[0], hot.astype(int), [0]]))))[::2]
    return float(sum(r for r in runs if r >= 3)) / a.size


def tonal_ratio(mono):
    S = np.abs(librosa.stft(mono, n_fft=4096, hop_length=1024)) ** 2
    spec = S.mean(axis=1); tot = spec.sum() + 1e-20
    taken = np.zeros_like(spec, bool); e = 0.0; n = 0
    for i in np.argsort(spec)[::-1]:
        if taken[max(0, i - 3):i + 4].any():
            continue
        lo, hi = max(0, i - 2), min(len(spec), i + 3)
        e += spec[lo:hi].sum(); taken[lo:hi] = True; n += 1
        if n >= 8:
            break
    return float(e / tot)


# --------------------------------------------------------------------------------------------
# Sélection
# --------------------------------------------------------------------------------------------
ITEMS = []
_counters = {}


# Début « serré » (le fichier commence 8 ms avant l'attaque) pour les impacts ; les sons qui montent
# progressivement (whoosh, glissades, éboulements, chute complète d'un corps, saut complet…) gardent leur début.
LOOSE_PREFIXES = ('coup_tres_lourd_kungfu', 'metal_tres_lourd', 'metal_chute', 'chute_corps_carrelage', 'glissade',
                  'saut_complet', 'pieds_traines', 'eboulement', 'debris_rocher', 'sol_craque')


def add(sub, prefix, src, pack, desc, tags, intensite, ev=None, t0=None, t1=None, bsb=None, reel=True,
        head_db=45, tail_db=55, note=None, tight=None, continu=False):
    key = (sub, prefix)
    _counters[key] = _counters.get(key, 0) + 1
    name = f"{prefix}_{_counters[key]:02d}.wav"
    if tight is None:
        tight = sub != 'whoosh' and not prefix.startswith(LOOSE_PREFIXES)
    ITEMS.append(dict(sub=sub, name=name, src=src, pack=pack, desc=desc, tags=tags, intensite=intensite, ev=ev,
                      t0=t0, t1=t1, bsb=bsb, reel=reel, head_db=head_db, tail_db=tail_db, note=note, tight=tight, continu=continu))


R = RAW
B = R + '/bsb/'
OWL = R + '/oga_sound-effects-pack/x_Owlish Media Sound Effects/'
FOLEY = R + '/oga_super-foley-pack/x_foley_pack/'

# ---------------- COUPS (poing / pied / corps, claques, ventre) ----------------
for i in [2459, 2460, 2461, 2462, 2464, 2465, 2466, 2467, 2468]:
    add('coups', 'coup_poing_moyen', B + f'{i}.flac', 'bsb',
        'Coup de poing bruité en studio (frappe sèche et claquante, petite queue) : coup moyen net.',
        ['poing', 'coup', 'impact', 'corps', 'bruitage'], 'moyenne', bsb=f'{i:04d}')
add('coups', 'coup_poing_lourd', B + '2463.flac', 'bsb',
    'Coup de poing bruité en studio, plus grave et plus gras que la série : coup appuyé.',
    ['poing', 'coup', 'impact', 'grave'], 'forte', bsb='2463')
for k in range(9):
    add('coups', 'coup_poing_lourd', B + '0444.flac', 'bsb',
        'Coup de poing bruité (série de 9) : impact mat et lourd, bien rond dans les basses.',
        ['poing', 'coup', 'impact', 'lourd', 'corps'], 'forte', ev=k, bsb='0444')
add('coups', 'coup_poing_lourd', B + '0105.wav', 'bsb',
    'Gros coup de poing (seulement l’impact : la voix « tiens » qui suit est coupée).',
    ['poing', 'coup', 'impact', 'lourd'], 'forte', ev=0, bsb='0105')
for k in range(1, 6):
    add('coups', 'coup_poing_tres_lourd', R + f'/oga_punch/x_qubodupPunch/qubodupPunch/qubodupPunch0{k}.flac', 'punch',
        'Coup de poing enregistré : attaque sèche puis grosse résonance grave, très lourd.',
        ['poing', 'coup', 'impact', 'tres_lourd', 'grave'], 'forte')
for k in range(6):
    add('coups', 'coup_sec_leger', B + '0806.wav', 'bsb',
        'Coup bruité avec la technique du cinéma (claquement très bref et aigu) : petit coup rapide, jab.',
        ['poing', 'jab', 'coup', 'rapide', 'leger', 'bruitage_cinema'], 'faible', ev=k, bsb='0806')
for f in ['thwack-01', 'thwack-10']:
    add('coups', 'coup_sec_leger', R + f'/oga_thwack-sounds/x_thwack-1.0/PCM/{f}.wav', 'thwack',
        'Petit « thwack » obtenu en frappant un objet : coup sec et léger.',
        ['coup', 'thwack', 'sec', 'leger'], 'faible')
for f in ['01', '04', '06', '08', '12', '13', '14', '17', '20', '21', '25', '26']:
    add('coups', 'coup_leger_fouette', R + f'/oga_40-wet-towel-clubpoundhitattack-sounds/x_wet_towel_on_body/wet_towel_on_body/wet_towel_on_body-{f}.flac',
        'wet_body', 'Serviette mouillée claquée sur un dos humain : coup rapide et charnu, idéal pour les enchaînements.',
        ['coup', 'corps', 'chair', 'rapide', 'combo', 'leger'], 'moyenne')
for k in [2, 9, 5, 0, 3, 6, 4, 10]:
    add('coups', 'claque', B + '0597.wav', 'bsb', 'Claque (gifle) bien sonore, peau contre peau.',
        ['claque', 'gifle', 'peau', 'humour'], 'moyenne', ev=k, bsb='0597')
add('coups', 'claque', OWL + 'Impacts/slap2.wav', 'owlish', 'Claque franche et brillante (gifle), peau contre peau.',
    ['claque', 'gifle', 'peau'], 'moyenne')
for k in [3, 1, 0]:
    add('coups', 'claque_poignet', FOLEY + 'wrist_slaps.wav', 'dklon_foley',
        'Claque sur le poignet / l’avant-bras (bruitage de film) : tape sèche, utile pour une main qui écarte un coup.',
        ['claque', 'poignet', 'avant_bras', 'tape'], 'moyenne', ev=k)
for k in [0, 2, 3, 1]:
    add('coups', 'claque_legere', B + '1152.flac', 'bsb', 'Petite tape / fessée : claque légère et courte (gag).',
        ['claque', 'tape', 'leger', 'humour'], 'faible', ev=k, bsb='1152')
for k in [2, 0, 6, 9, 5]:
    add('coups', 'coup_ventre', FOLEY + 'chest_hit.wav', 'dklon_foley',
        'Coup porté sur la poitrine / le ventre (bruitage de film) : impact sourd et étouffé dans le corps.',
        ['ventre', 'poitrine', 'corps', 'sourd', 'coup'], 'moyenne', ev=k)
for f in ['djembe2', 'djembe3', 'djembe1']:
    add('coups', 'coup_ventre_sourd', OWL + f'Impacts/{f}.wav', 'owlish',
        'Frappe à main nue sur la peau d’un djembé : « boum » sourd et rond, à utiliser comme coup dans le ventre.',
        ['ventre', 'sourd', 'grave', 'main', 'corps'], 'moyenne')
for k in [0, 1, 3, 4]:
    add('coups', 'coup_lourd_cuir', FOLEY + 'leather_hits.wav', 'dklon_foley',
        'Coup lourd sur du cuir (veste / gant), bruitage de film : impact claquant avec froissement de cuir.',
        ['coup', 'cuir', 'lourd', 'corps', 'pied'], 'forte', ev=k)
for f in ['1', '3', '4', '8', '12', '16']:
    add('coups', 'coup_tres_lourd_kungfu', R + f'/oga_punch-slap-n-kick/x_hits/{f}.ogg', 'cgeffex',
        'Coup de poing / pied style film de kung-fu (enregistrement retravaillé, compressé, queue grave) : très lourd.',
        ['poing', 'pied', 'kung_fu', 'tres_lourd', 'cinema'], 'forte',
        note='source déjà très compressée (crête au-dessus de 0 dBFS dans le fichier OGG, sans plateau d’écrêtage)')

# ---------------- METAL (frapper un robot) ----------------
for k in range(1, 11):
    add('metal', 'metal_clank', R + f'/soundimage_combat/Clank_{k}.mp3', 'soundimage',
        'Clank métallique net (métal frappé), avec résonance courte : coup sur l’armure d’un robot.',
        ['metal', 'clank', 'robot', 'armure', 'impact'], 'forte')
for k in [2, 6, 8, 10, 11, 13, 14, 16, 22, 24]:
    add('metal', 'metal_clang_fonte', R + f'/oga_33-metal-clang-sounds-cast-iron-pans/x_cast_iron_clangs/cast iron clangs - Marker #{k}.wav',
        'castiron', 'Clang de fonte (poêle / cocotte en fonte frappée) : choc métallique lourd qui résonne.',
        ['metal', 'clang', 'fonte', 'robot', 'lourd', 'resonance'], 'forte')
for k in ['01', '04', '06', '08', '11', '14']:
    add('metal', 'metal_sourd', R + f'/oga_27-metal-audio-samples-sfx/x_27-Metal-Audio-Samples-blacklodgegames.com_/27-Metal-Audio-Samples-blacklodgegames.com/dull_metal_collision_{k}_44k_32bit_stereo.wav',
        'blacklodge', 'Collision métallique sourde (tôle épaisse cognée) : impact mat sur une carcasse de robot.',
        ['metal', 'sourd', 'robot', 'carcasse', 'impact'], 'moyenne')
for f in ['thud2', 'thud3']:
    add('metal', 'metal_sourd', R + f'/oga_metal-impact-sounds/{f}.wav', 'bmaczero',
        'Coup sourd sur du métal (bruit mat, peu de résonance).', ['metal', 'sourd', 'thud', 'robot'], 'moyenne')
# (« metalthunk » de ycake retiré au contrôle : bruit de fond fort et grosse dérive basse fréquence)
for f, d in [('01', 'Petit coup sec sur une pièce de métal : « tink » bref, coup léger sur un robot.'),
             ('02', 'Coup sur du métal fin : tintement aigu et vibrant (plaque d’armure qui vibre).'),
             ('03', 'Coup sur une pièce de métal épaisse : impact mat avec un peu de résonance grave.'),
             ('04', 'Coup sur du métal creux : « bong » court qui sonne (carcasse de robot).'),
             ('05', 'Coup sec sur du métal : impact net, résonance brève.')]:
    add('metal', 'metal_coup', R + f'/oga_100-cc0-metal-and-wood-sfx/x_100-CC0-wood-metal-SFX/metal_hit_{f}.ogg', 'rubberduck100',
        d, ['metal', 'coup', 'robot', 'impact'], 'moyenne')
for k in [5, 7, 3, 4, 1]:
    add('metal', 'metal_pelle', B + '1084.flac', 'bsb',
        'Coup de pelle métallique sur un objet dur : « bong » métallique violent (coup sur la tête d’un robot).',
        ['metal', 'pelle', 'robot', 'tete', 'violent', 'humour'], 'forte', ev=k, bsb='1084')
for k in [1, 3, 0, 2, 6]:
    add('metal', 'metal_choc', B + '0706.wav', 'bsb', 'Hache frappant un coin métallique : choc métal contre métal, sec et aigu.',
        ['metal', 'choc', 'metal_contre_metal', 'robot'], 'forte', ev=k, bsb='0706')
add('metal', 'metal_tres_lourd', B + '2358.flac', 'bsb',
    'Grande barrière métallique qui claque : énorme impact métallique (coup ravageur sur un robot).',
    ['metal', 'tres_lourd', 'robot', 'claque', 'enorme'], 'forte', ev=1, bsb='2358')
add('metal', 'metal_tres_lourd', B + '2359.flac', 'bsb',
    'Grande barrière métallique qui claque (grincement puis gros choc).', ['metal', 'tres_lourd', 'robot', 'grincement'],
    'forte', bsb='2359')
add('metal', 'metal_tres_lourd', B + '2360.flac', 'bsb', 'Grande barrière métallique qui claque : impact lourd et métallique.',
    ['metal', 'tres_lourd', 'robot'], 'forte', bsb='2360')
for i, d in [('0382', 'Fond d’une très lourde poêle en aluminium frappé : « tonk » métallique grave.'),
             ('0383', 'Bord d’une lourde poêle en aluminium frappé : tintement métallique clair.'),
             ('0386', 'Fond d’une petite casserole en cuivre frappé : « tink » métallique court.')]:
    add('metal', 'metal_resonant', B + f'{i}.wav', 'bsb', d, ['metal', 'resonant', 'tonk', 'robot'], 'moyenne', bsb=i,
        tail_db=45)
for f in ['clink1_0', 'clink2', 'clink3']:
    add('metal', 'metal_leger', R + f'/oga_metal-impact-sounds/{f}.wav', 'bmaczero',
        'Petit choc métallique clair (clink) : touche légère sur le métal.', ['metal', 'clink', 'leger'], 'faible')
add('metal', 'metal_impact', R + '/oga_impact/x_qubodupImpact/qubodupImpact/qubodupImpactMetal.flac', 'impact',
    'Impact d’un objet sur du métal : attaque dure, petite résonance.', ['metal', 'impact', 'robot'], 'moyenne')
for f in ['metal1', 'metal3', 'metal6']:
    add('metal', 'metal_cliquetis', R + f'/oga_wood-and-metal-sound-effects-volume-2/x_wood_and_metal_vol.2_0/wood_and_metal_vol.2/{f}.aif',
        'ogrebane2', 'Outils de cheminée en fer qui s’entrechoquent : impact métallique avec cliquetis.',
        ['metal', 'cliquetis', 'ferraille', 'robot'], 'moyenne')
for k in [2, 5, 7]:
    add('metal', 'metal_grave', R + f'/oga_metal-clang-sounds/x_clangs/clang - Marker #{k}.wav', 'bartclang',
        'Clang métallique grave et long (grosse pièce de métal) : impact lourd sur un gros robot.',
        ['metal', 'grave', 'clang', 'gros_robot', 'resonance'], 'forte', tail_db=42)
for i in ['1772', '1774', '1776', '1778']:
    add('metal', 'metal_chute', B + f'{i}.flac', 'bsb',
        'Barre(s) d’acier qui tombe(nt) sur un chemin et rebondissent : pièces de robot qui tombent au sol.',
        ['metal', 'chute', 'rebond', 'debris_metal', 'robot'], 'moyenne', bsb=i)
for k in [16, 11, 10, 13]:
    add('metal', 'metal_masse', R + '/oga_medieval-sound-effects-weapon-impacts/x_sel/Mace Axe Blade and Haft.wav', 'med_imp',
        'Masse d’armes contre la lame d’une hache : gros choc métal contre métal.',
        ['metal', 'masse', 'metal_contre_metal', 'robot', 'lourd'], 'forte', ev=k)

# ---------------- PARADES / BLOCAGES / CHOCS ----------------
for k in ['1', '2', '4', '5', '8', '9']:
    add('parades', 'parade_garde', R + f'/oga_10-impactshield-blocks/x_impact_-_starninjas/impact.{k}.ogg', 'starninjas_imp',
        'Frappe sur un carton épais : blocage mat, garde ou avant-bras qui encaisse.',
        ['parade', 'blocage', 'garde', 'avant_bras', 'sourd'], 'moyenne')
for k in [1, 3, 0]:
    add('parades', 'choc_batons', R + '/oga_medieval-sound-effects-weapon-impacts/x_sel/Axe Spear Haft on Haft.wav', 'med_imp',
        'Deux manches en bois qui s’entrechoquent : choc sec, comme deux coups qui se rencontrent.',
        ['choc', 'parade', 'coups_qui_se_rencontrent', 'bois', 'sec'], 'forte', ev=k)
for k in [2, 3, 7]:
    add('parades', 'choc_batons', R + '/oga_medieval-sound-effects-weapon-impacts/x_sel/Spear Spear Haft on Haft.wav', 'med_imp',
        'Deux hampes de lance en bois qui se heurtent : choc net de deux frappes qui se rencontrent.',
        ['choc', 'parade', 'coups_qui_se_rencontrent', 'bois'], 'forte', ev=k)
for k in [5, 2, 0]:
    add('parades', 'parade_lourde', R + '/oga_medieval-sound-effects-weapon-impacts/x_sel/Mace Spear Haft.wav', 'med_imp',
        'Masse qui frappe un manche en bois tenu en garde : blocage lourd et sec.',
        ['parade', 'blocage', 'lourd', 'bois'], 'forte', ev=k)
for f in ['01', '04', '05', '12', '13']:
    add('parades', 'parade_sourde', R + f'/oga_75-cc0-breaking-falling-hit-sfx/x_sfx_breaking_and_falling/bfh1_hit_{f}.ogg',
        'rubberduck', 'Coup sourd sur un objet : blocage bref, coup arrêté par la garde.',
        ['parade', 'blocage', 'sourd', 'bref'], 'moyenne')
add('parades', 'choc_sec_bois', R + '/oga_impact/x_qubodupImpact/qubodupImpact/qubodupImpactWood.flac', 'impact',
    'Impact sec sur du bois : petit choc de parade.', ['parade', 'choc', 'bois', 'sec'], 'moyenne')

# ---------------- CHUTES / GLISSADES / MUR ----------------
for i in ['2452', '2453', '2454', '2455', '2456']:
    add('chutes', 'chute_corps_carrelage', B + f'{i}.flac', 'bsb',
        'Un homme qui tombe de tout son long sur un carrelage (vêtements, corps, mains) : vraie chute de corps.',
        ['chute', 'corps', 'sol_dur', 'ko', 'lourd'], 'forte', bsb=i)
for k in [0, 1, 2, 3, 4]:
    add('chutes', 'chute_corps_sol', FOLEY + 'body_hit_on_ground.wav', 'dklon_foley',
        'Corps qui heurte le sol (bruitage de film) : impact lourd et étouffé.',
        ['chute', 'corps', 'sol', 'lourd', 'projete'], 'forte', ev=k)
for k in [0, 1, 3, 4]:
    add('chutes', 'chute_corps_sourde', R + '/oga_body-hitting-ground/body_hits.wav', 'dklon_body',
        'Gros livre enveloppé dans une serviette jeté au sol : chute de corps sourde.',
        ['chute', 'corps', 'sourd', 'sol'], 'forte', ev=k)
for f in ['01', '03', '04', '05', '07', '09', '10', '12']:
    add('chutes', 'impact_sol_lourd', R + f'/oga_12-wet-towel-hittingfallingpunching-floor-sounds/x_wet_towel_on_floor/wet_towel_on_floor/wet_towel_on_floor-{f}.flac',
        'wet_floor', 'Serviette mouillée projetée sur un sol en pierre : gros « flop » de corps qui s’écrase (sol ou mur).',
        ['chute', 'impact', 'corps', 'projete', 'mur', 'lourd', 'reception_lourde'], 'forte')
for f in ['01', '02', '03', '04']:
    add('chutes', 'impact_mur', R + f'/oga_100-cc0-metal-and-wood-sfx/x_100-CC0-wood-metal-SFX/wood_slam_{f}.ogg', 'rubberduck100',
        'Panneau de bois claqué violemment : gros choc sourd contre une paroi — perso projeté contre un mur / une porte.',
        ['projete', 'mur', 'impact', 'bois', 'lourd', 'porte'], 'forte')
add('chutes', 'impact_mur_metal', R + '/oga_100-cc0-metal-and-wood-sfx/x_100-CC0-wood-metal-SFX/metal_slam_01.ogg', 'rubberduck100',
    'Paroi métallique claquée : choc lourd avec vibration de tôle — perso projeté contre une paroi en métal (base, robot).',
    ['projete', 'mur', 'metal', 'impact', 'lourd'], 'forte')
for k in [5, 3, 4, 0]:
    add('chutes', 'chute_sac', B + '0576.wav', 'bsb', 'Sac en toile jeté par terre : chute molle et mate (corps qui s’affale).',
        ['chute', 'sac', 'mou', 'sol', 'affale'], 'moyenne', ev=k, bsb='0576')
add('chutes', 'chute_legere', R + '/oga_bone-fall-ledge-climbing-impact-yo-frankie/x_impactetc/impactetc/impactfall1.flac',
    'yofrankie', 'Petite chute / atterrissage maladroit (bruitage du jeu Yo Frankie!).', ['chute', 'leger', 'atterrissage'],
    'faible')
for k in [3, 4, 5, 7, 8, 6, 1, 2]:
    add('chutes', 'glissade_pierre', R + f'/oga_scrapes/x_scrapes/scrape-{k}.wav', 'scrapes',
        'Objet traîné sur un parpaing : frottement râpeux sur la pierre, glissade / dérapage sur sol dur.',
        ['glissade', 'derapage', 'pierre', 'frottement', 'trainer'], 'moyenne', continu=True)
for k in [86, 36, 85, 21, 1, 26, 32]:
    add('chutes', 'glissade_terre', B + '1305.flac', 'bsb',
        'Pelle qui racle la terre : raclement terreux, glissade / dérapage dans la terre.',
        ['glissade', 'derapage', 'terre', 'raclement'], 'moyenne', ev=k, bsb='1305')
for f in ['scrape1', 'scrape2']:
    add('chutes', 'glissade_legere', OWL + f'Impacts/{f}.wav', 'owlish', 'Léger frottement / raclement court : petite glissade.',
        ['glissade', 'frottement', 'leger'], 'faible')

# ---------------- PAS / SAUTS / ATTERRISSAGES ----------------
for i, ev, surf, d in [('1835', 1, 'beton', 'béton'), ('1836', 0, 'beton', 'béton'), ('1837', 2, 'terre', 'chemin de terre'),
                       ('1838', 1, 'terre', 'chemin de terre'), ('1839', 1, 'herbe', 'herbe'), ('1840', 1, 'herbe', 'herbe'),
                       ('1841', 1, 'bois', 'ponton en bois'), ('1842', 1, 'bois', 'ponton en bois')]:
    add('pas', f'atterrissage_{surf}', B + f'{i}.flac', 'bsb',
        f'Réception d’un saut pieds joints sur {d} (enregistrement réel).',
        ['atterrissage', 'saut', 'reception', surf], 'moyenne', ev=ev, bsb=i)
for i, surf, d, t0, t1 in [('1835', 'beton', 'béton', 0.50, 1.50), ('1838', 'terre', 'chemin de terre', 0.40, 1.45),
                           ('1840', 'herbe', 'herbe', 0.45, 1.40)]:
    add('pas', f'saut_complet_{surf}', B + f'{i}.flac', 'bsb',
        f'Saut complet sur {d} : léger frottement d’appel puis réception.', ['saut', 'impulsion', 'atterrissage', surf],
        'moyenne', bsb=i, t0=t0, t1=t1)
add('pas', 'reception_lourde', R + '/oga_jump-landing-sound/jumpland.wav', 'jumpland',
    'Réception d’un saut, appuyée (corps + pieds).', ['atterrissage', 'reception', 'lourd'], 'forte')
add('pas', 'reception_tres_lourde', R + '/oga_thud-underfoot/Thud Underfoot.wav', 'spooky_thud',
    'Porte en bois qui tombe à plat sur un sol de terre : gros « boum » sourd, réception très lourde / atterrissage en force.',
    ['atterrissage', 'reception', 'tres_lourd', 'terre', 'sourd'], 'forte', tail_db=50)
# (SandL3 retiré : le début du pas suivant traîne à la fin du fichier source)
for f in ['SandL1', 'SandR1', 'SandL2', 'SandR2']:
    add('pas', 'pas_herbe', R + f'/oga_fantozzis-footsteps-grasssand-stone/x_Fantozzi-footsteps/Fantozzi-footsteps/flac/Fantozzi-{f}.flac',
        'fantozzi', 'Pas sur sable / herbe (un seul pas).', ['pas', 'herbe', 'sable', 'marche'], 'faible')
for f in ['StoneL1', 'StoneR1', 'StoneL2', 'StoneR2', 'StoneL3', 'StoneR3']:
    add('pas', 'pas_pierre', R + f'/oga_fantozzis-footsteps-grasssand-stone/x_Fantozzi-footsteps/Fantozzi-footsteps/flac/Fantozzi-{f}.flac',
        'fantozzi', 'Pas sur pierre / sol dur (un seul pas).', ['pas', 'pierre', 'sol_dur', 'marche'], 'faible')
for k in [1, 2, 3, 4]:
    add('pas', 'pas_dur', OWL + f'Footsteps/hard-footstep{k}.wav', 'owlish', 'Pas appuyé de chaussure sur sol dur.',
        ['pas', 'sol_dur', 'chaussure'], 'faible')
for k in [1, 2, 3, 4]:
    add('pas', 'pas_baskets', OWL + f'Footsteps/step{k}.wav', 'owlish', 'Pas en baskets sur sol dur.',
        ['pas', 'baskets', 'sol_dur'], 'faible')
for k in [0, 1, 2, 7, 14, 12]:
    add('pas', 'course', OWL + 'Footsteps/running-shoes-2.wav', 'owlish', 'Foulée de course en chaussures (un pas).',
        ['course', 'pas', 'rapide'], 'faible', ev=k)
for k in [1, 3, 7, 9, 18, 20, 22]:
    add('pas', 'course_beton', B + '0514.flac', 'bsb', 'Foulée de course en baskets sur béton (un pas).',
        ['course', 'pas', 'beton', 'rapide'], 'faible', ev=k, bsb='0514')
for k in [18, 24, 13, 0]:
    add('pas', 'pas_herbe_rapide', B + '1254.flac', 'bsb', 'Pas rapide dans l’herbe (un pas).', ['pas', 'herbe', 'rapide'],
        'faible', ev=k, bsb='1254')
for k in [0, 1, 4]:
    add('pas', 'pas_gravier', B + '0510.wav', 'bsb', 'Pas sur du gravier (crissement).', ['pas', 'gravier', 'terre'],
        'faible', ev=k, bsb='0510')
add('pas', 'pas_gravier', R + '/oga_different-steps-on-wood-stone-leaves-gravel-and-mud/x_[kdd]DifferentSteps_0/gravel.ogg',
    'tinyworlds', 'Pas sur du gravier.', ['pas', 'gravier'], 'faible')
for k in [24, 34, 2, 33]:
    add('pas', 'pas_escalier_pierre', B + '0606.flac', 'bsb', 'Pas de chaussure sur une marche en pierre (un pas).',
        ['pas', 'pierre', 'escalier'], 'faible', ev=k, bsb='0606')
add('pas', 'pas_pierre', R + '/oga_different-steps-on-wood-stone-leaves-gravel-and-mud/x_[kdd]DifferentSteps_0/stone01.ogg',
    'tinyworlds', 'Pas sur pierre.', ['pas', 'pierre'], 'faible')
add('pas', 'pas_boue', R + '/oga_different-steps-on-wood-stone-leaves-gravel-and-mud/x_[kdd]DifferentSteps_0/mud02.ogg',
    'tinyworlds', 'Pas dans la boue / terre humide.', ['pas', 'boue', 'terre'], 'faible')
for k in [0, 2, 3, 6]:
    add('pas', 'pieds_traines', FOLEY + 'shuffling_movement.wav', 'dklon_foley',
        'Pieds qui frottent / se replacent au sol (bruitage) : mise en garde, petit pas de côté.',
        ['pas', 'frottement', 'garde', 'replacement'], 'faible', ev=k)

# ---------------- SOL : pierre, débris, craquements ----------------
for k in [1, 9, 10, 11, 12, 21, 24, 8, 4, 5]:
    add('sol', 'debris_pierres', B + '1022.flac', 'bsb',
        'Galets de 1 à 3 kg qui tombent sur un tas de pierres : impact pierreux + petits débris qui roulent.',
        ['debris', 'pierre', 'impact', 'eboulis'], 'moyenne', ev=k, bsb='1022')
add('sol', 'eboulement', R + '/oga_falling-rock/Falling Rock.wav', 'spooky_rock',
    'Pierres qui dégringolent (éboulement) pendant plusieurs secondes.', ['eboulement', 'pierre', 'debris', 'long'], 'forte',
    ev=1)
add('sol', 'eboulement', R + '/oga_cave-in/cave_in_-_starninjas_0.ogg', 'cavein',
    'Grondement d’éboulement (lentilles versées dans une marmite, enregistrement ralenti et égalisé) : sol qui s’effondre.',
    ['eboulement', 'grondement', 'sol', 'effondrement'], 'forte', t0=0.0, continu=True,
    note='enregistrement réel retravaillé (ralenti + égalisation) par l’auteur')
for f in ['01', '02', '03', '04']:
    add('sol', 'craquement_sec', R + f'/oga_100-cc0-metal-and-wood-sfx/x_100-CC0-wood-metal-SFX/wood_cracking_{f}.ogg', 'rubberduck100',
        'Bois qui craque d’un coup : craquement sec et court — le sol qui commence à se fendre sous l’impact.',
        ['craquement', 'fissure', 'sol', 'sec', 'bois'], 'moyenne')
for f in ['01', '02']:
    add('sol', 'fracas_bois', R + f'/oga_100-cc0-metal-and-wood-sfx/x_100-CC0-wood-metal-SFX/wood_breaking_{f}.ogg', 'rubberduck100',
        'Bois qui se brise avec éclats : fracas + petits débris (plancher, caisse ou décor qui cède).',
        ['cassure', 'debris', 'bois', 'fracas', 'decor'], 'forte')
for k in range(4):
    add('sol', 'impact_pierre', R + '/oga_mining-pick/Pick Hitting Rock.wav', 'spooky_pick',
        'Pioche qui frappe la roche : impact dur et minéral sur la pierre.', ['pierre', 'impact', 'roche', 'dur'], 'forte', ev=k)
add('sol', 'impact_pierre', R + '/oga_impact/x_qubodupImpact/qubodupImpact/qubodupImpactStone.flac', 'impact',
    'Impact d’un objet sur de la pierre.', ['pierre', 'impact'], 'moyenne')
for f in ['rock_breaking_01', 'rock_breaking_02', 'rock_breaking_03', 'rock_falling_01', 'rock_falling_03', 'rock_falling_05',
          'rock_falling_07', 'rock_falling_09', 'rock_hit_01']:
    add('sol', 'debris_rocher', R + f'/oga_75-cc0-breaking-falling-hit-sfx/x_sfx_breaking_and_falling/bfh1_{f}.ogg', 'rubberduck',
        'Morceaux de roche qui cassent / tombent : petits débris pierreux.', ['debris', 'pierre', 'cassure', 'chute'], 'moyenne')
for k in [1, 2, 3, 4, 6, 8]:
    add('sol', 'sol_craque', R + f'/oga_deep-bone-crackbreak-sfx/x_deep_breaks/Deep Break {k}.wav', 'deepbreak',
        'Série de craquements profonds (os / matière qui casse) : le sol qui se fissure sous un impact.',
        ['craquement', 'fissure', 'sol', 'cassure'], 'moyenne')

# ---------------- WHOOSH / SWISH ----------------
for k in [7, 8, 6, 1, 5, 0]:
    add('whoosh', 'whoosh_rapide', B + '0572.wav', 'bsb', 'Lame qui fend l’air : swish très court et rapide (coup de poing / pied qui part).',
        ['whoosh', 'swish', 'rapide', 'court'], 'moyenne', ev=k, bsb='0572')
for k in [7, 8, 2, 10, 4]:
    add('whoosh', 'whoosh_rapide', B + '0573.flac', 'bsb', 'Épée ou flèche qui fend l’air : swish très court et sifflant.',
        ['whoosh', 'swish', 'rapide', 'court'], 'moyenne', ev=k, bsb='0573')
add('whoosh', 'whoosh_rapide', B + '0128.flac', 'bsb', 'Épée qui fend l’air : swish rapide.', ['whoosh', 'swish', 'rapide'],
    'moyenne', bsb='0128')
for f in ['01', '07', '08', '10', '12', '18', '22']:
    add('whoosh', 'whoosh_tres_court', R + f'/oga_swish-bamboo-stick-weapon-swhoshes/x_swoshes/swosh-{f}.flac', 'bamboo',
        'Bâton de bambou agité devant le micro : swish très court et vif.', ['whoosh', 'swish', 'tres_court', 'rapide', 'bambou'],
        'faible')
for f in ['03', '05', '14', '16', '20', '26', '29', '34', '38', '40', '43']:
    add('whoosh', 'whoosh_moyen', R + f'/oga_swish-bamboo-stick-weapon-swhoshes/x_swoshes/swosh-{f}.flac', 'bamboo',
        'Bâton de bambou balancé : whoosh moyen avec souffle d’air.', ['whoosh', 'moyen', 'bambou', 'mouvement'], 'moyenne')
for i, d in [('1797', 'long bâton en bois'), ('1798', 'gros bambou'), ('1799', 'plaque de bois'), ('1802', 'plaque de bois')]:
    add('whoosh', 'whoosh_moyen', B + f'{i}.flac', 'bsb', f'Whoosh fait avec un {d} : mouvement d’air ample.',
        ['whoosh', 'moyen', 'mouvement'], 'moyenne', bsb=i)
for i, d in [('1795', 'longue corde'), ('1796', 'longue corde')]:
    add('whoosh', 'whoosh_lourd', B + f'{i}.flac', 'bsb', f'Whoosh fait avec une {d} : souffle grave et ample, coup lourd qui part.',
        ['whoosh', 'lourd', 'ample', 'grave'], 'forte', bsb=i)
for f, evs in [('Axe Swing', [8, 7, 3, 4, 5]), ('Seax Swing', [3, 0, 8]), ('Dagger Swing', [1, 5, 3]),
               ('Katana Swing', [7, 5]), ('Spear Swing', [3, 1])]:
    for k in evs:
        add('whoosh', 'whoosh_lourd', R + f'/oga_medieval-sound-effects-weapon-textures/x_sel/{f}.wav', 'med_tex',
            f'Vraie arme balancée dans l’air ({f.split()[0].lower()}) : whoosh grave et puissant.',
            ['whoosh', 'lourd', 'grave', 'puissant', 'arme'], 'forte', ev=k)
for i, d in [('1800', 'tube métallique'), ('1801', 'tube métallique')]:
    add('whoosh', 'dash_rapide', B + f'{i}.flac', 'bsb', f'Whoosh sifflant fait avec un {d} : passage très rapide.',
        ['whoosh', 'dash', 'sifflant', 'vitesse'], 'moyenne', bsb=i)
for k in range(3):
    add('whoosh', 'dash_ultra_rapide', R + '/oga_medieval-sound-effects-weapon-textures/x_sel/Crossbow Bolt Passby.wav', 'med_tex',
        'Carreau d’arbalète qui passe tout près : « zip » ultra-rapide (dash, téléportation de vitesse).',
        ['whoosh', 'dash', 'ultra_rapide', 'passage', 'vitesse'], 'moyenne', ev=k)
for k in [3, 6, 7]:
    add('whoosh', 'dash_ultra_rapide', R + '/oga_medieval-sound-effects-weapon-textures/x_sel/Scythian Recurve Heavy Arrow Passby.wav',
        'med_tex', 'Flèche lourde qui passe en sifflant : passage ultra-rapide.', ['whoosh', 'dash', 'ultra_rapide', 'sifflement'],
        'moyenne', ev=k)
for k in [1, 3, 2, 8, 7]:
    add('whoosh', 'whoosh_vetement', R + '/oga_cloth-swing-sounds/cloth_sounds.flac', 'vinrax_cloth',
        'Vêtement fouetté / balancé : froissement d’habit sur un mouvement brusque (esquive, demi-tour).',
        ['whoosh', 'tissu', 'vetement', 'esquive', 'mouvement'], 'faible', ev=k)
for i in ['1787', '1788', '1789']:
    add('whoosh', 'whoosh_tissu', B + f'{i}.flac', 'bsb', 'Drapeau en nylon secoué : claquement de tissu (cape, gros mouvement).',
        ['whoosh', 'tissu', 'cape', 'claquement'], 'faible', bsb=i)


# --------------------------------------------------------------------------------------------
# Traitement
# --------------------------------------------------------------------------------------------

def process(it):
    y, sr = load(it['src'])
    if sr > SR:  # sources 96/192 kHz : on passe d'abord en 48 kHz (le bruit ultrasonore fausse la détection)
        y = np.stack([librosa.resample(c.astype(np.float64), orig_sr=sr, target_sr=SR, res_type='soxr_vhq') for c in y])
        sr = SR
    seg = extract(y, sr, it['ev'], it['t0'], it['t1'])
    src_plateau = plateau_ratio(seg)
    seg = trim(seg, sr, it['head_db'], it['tail_db'], it['tight'], it['continu'])
    ch = seg.shape[0]
    if ch == 2:
        d = np.sqrt(np.mean((seg[0] - seg[1]) ** 2)) / (np.sqrt(np.mean(seg ** 2)) + 1e-12)
        if d < 0.1:  # stéréo factice (deux canaux identiques) -> mono
            seg = seg.mean(axis=0, keepdims=True)
    elif ch > 2:
        seg = seg[:2]
    if sr != SR:
        seg = np.stack([librosa.resample(c.astype(np.float64), orig_sr=sr, target_sr=SR, res_type='soxr_vhq') for c in seg])
    seg = fades(seg, SR)
    pk = np.abs(seg).max()
    seg = seg * (PEAK / pk)
    out = os.path.join(OUT, it['sub'], it['name'])
    sf.write(out, seg.T.astype(np.float32), SR, subtype='PCM_16')
    # contrôle sur le fichier écrit
    z, zsr = sf.read(out, always_2d=True)
    zm = z.mean(axis=1)
    dur = len(zm) / zsr
    peak_db = 20 * np.log10(np.abs(z).max() + 1e-12)
    rms_db = 20 * np.log10(np.sqrt(np.mean(zm ** 2)) + 1e-12)
    flat = float(np.median(librosa.feature.spectral_flatness(y=zm.astype(np.float32) + 1e-9, n_fft=1024, hop_length=256)))
    ton = tonal_ratio(zm.astype(np.float32))
    env2 = envelope(zm, zsr, win=0.002)
    impact_s = float(np.argmax(env2 >= env2.max() - 6)) / zsr  # instant où le son devient fort (pic - 6 dB)
    return dict(dur=round(dur, 3), peak_db=round(peak_db, 2), rms_db=round(rms_db, 1), ch=z.shape[1], flat=round(flat, 4),
                tonal=round(ton, 3), plateau_src=round(src_plateau, 5), impact_s=round(impact_s, 3))


def main():
    missing = [it['src'] for it in ITEMS if not os.path.exists(it['src'])]
    if missing:
        sys.exit('sources manquantes :\n' + '\n'.join(missing))
    for sub in sorted({it['sub'] for it in ITEMS}):
        d = os.path.join(OUT, sub)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith('.wav') or f == 'catalog.json':
                    os.remove(os.path.join(d, f))
        os.makedirs(d, exist_ok=True)
    catalog, report = [], []
    for it in ITEMS:
        q = process(it)
        P = dict(PACKS[it['pack']])
        if it['bsb']:
            m = BSB_META[it['bsb']]
            P['source'] = m['url']
            P['pack'] = f"BigSoundBank : « {m['title']} » (#{it['bsb']})"
            if 'Kellian' in m['desc']:
                P['auteur'] = 'Joseph Sardin (avec Kellian F. et Yoann B.)'
        e = dict(fichier=f"combat/{it['sub']}/{it['name']}", categorie=f"combat/{it['sub']}", tags=it['tags'],
                 description=it['desc'], duree_s=q['dur'], intensite=it['intensite'], source=P['source'], pack=P['pack'],
                 auteur=P['auteur'], licence=P['licence'], enregistrement_reel=it['reel'], impact_s=q['impact_s'])
        if it['note']:
            e['note'] = it['note']
        catalog.append(e)
        report.append((e['fichier'], q))
        print(f"{e['fichier']:55s} {q['dur']:6.2f}s ch{q['ch']} pk{q['peak_db']:6.2f} rms{q['rms_db']:6.1f} "
              f"flat{q['flat']:.3f} ton{q['tonal']:.2f} plat{q['plateau_src']:.4f}")
    json.dump(catalog, open(os.path.join(OUT, 'catalog.json'), 'w'), ensure_ascii=False, indent=1)
    for sub in sorted({it['sub'] for it in ITEMS}):
        json.dump([c for c in catalog if c['categorie'] == f'combat/{sub}'],
                  open(os.path.join(OUT, sub, 'catalog.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(report, open(os.path.join(RAW, 'combat_controle.json'), 'w'), indent=0)
    write_credits(catalog, os.path.join(OUT, 'CREDITS.txt'), 'combat')
    for sub in sorted({it['sub'] for it in ITEMS}):
        write_credits([c for c in catalog if c['categorie'] == f'combat/{sub}'], os.path.join(OUT, sub, 'CREDITS.txt'),
                      f'combat/{sub}')
    print(len(catalog), 'fichiers')


def write_credits(entries, path, titre):
    """CREDITS.txt : une fiche par source (page web), avec auteur, pack, URL, licence et la liste des fichiers."""
    groups = {}
    for e in entries:
        groups.setdefault((e['source'], e['pack'], e['auteur'], e['licence']), []).append(e['fichier'].split('/')[-1])
    attrib = sorted({(a, pk, src, lic) for (src, pk, a, lic) in groups if not lic.startswith('CC0')})
    L = [f'CRÉDITS DES BRUITAGES — assets/sfx/{titre}/',
         '=' * 72,
         'Uniquement de vrais enregistrements téléchargés (aucun son synthétisé par nous).',
         'Traitement appliqué : découpe, suppression du silence, fondu 5 ms / 10 ms, 48 kHz 16 bits, crête -1 dBFS.',
         f'{len(entries)} fichiers, {len(groups)} sources.', '',
         'À METTRE DANS LE GÉNÉRIQUE (licences avec attribution obligatoire) :']
    if attrib:
        for a, pk, src, lic in attrib:
            L.append(f'  - « {pk} » par {a} — {lic} — {src}')
    else:
        L.append('  (aucune : toutes les sources de ce dossier sont en CC0 / domaine public)')
    L += ['  Les sources CC0 (BigSoundBank / Joseph Sardin, etc.) ne demandent rien, mais on les remercie aussi.', '',
          'DÉTAIL PAR SOURCE', '-' * 72]
    for (src, pk, a, lic), files in sorted(groups.items(), key=lambda kv: (kv[0][3].startswith('CC0'), kv[0][1])):
        L += [f'Pack    : {pk}', f'Auteur  : {a}', f'Licence : {lic}', f'URL     : {src}',
              f'Fichiers ({len(files)}) : ' + ', '.join(sorted(files)), '']
    L += ['Licences : CC0 1.0 = https://creativecommons.org/publicdomain/zero/1.0/',
          '           CC-BY 3.0 = https://creativecommons.org/licenses/by/3.0/ ; CC-BY 4.0 = https://creativecommons.org/licenses/by/4.0/',
          '           Soundimage = https://soundimage.org/ (attribution : « Sound effects: Eric Matyas, www.soundimage.org »)']
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
