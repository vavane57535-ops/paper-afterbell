"""Fabrication des banques de bruitages tech/, ambiance/ et voix/ (aucun son synthétisé ici).

Lancer depuis la racine du dépôt :  python3 -I assets/sfx/tech/fabrication.py [tech|ambiance|voix ...]

Uniquement de vrais enregistrements téléchargés (BigSoundBank CC0, OpenGameArt CC0/CC-BY, Soundimage) rangés bruts
dans assets/sfx/_raw/. Traitements appliqués, et seulement ceux-là : découpe, conversion 48 kHz 16 bits (mono si la
source est mono ou quasi mono), enlèvement du silence de début (et de la fin silencieuse), fondu d'entrée 5 ms et de
sortie 10 ms, normalisation de crête à -1 dBFS.
Les listes de sons (ITEMS) disent pour chaque fichier : source, morceau gardé, description de ce qu'on entend.
"""
import os, sys, json, re, subprocess
import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SFX = os.path.join(ROOT, 'assets', 'sfx')
RAW = os.path.join(SFX, '_raw')
HERE = os.path.join(SFX, 'tech')
SR = 48000
PEAK = 10 ** (-1 / 20)

BSB = json.load(open(os.path.join(HERE, '_sources_bsb.json'), encoding='utf-8'))
OGA_ALL = json.load(open(os.path.join(HERE, '_sources_oga_all.json'), encoding='utf-8')) \
    if os.path.exists(os.path.join(HERE, '_sources_oga_all.json')) else {}
OGA_USED = os.path.join(HERE, '_sources_oga.json')
if not OGA_ALL and os.path.exists(OGA_USED):
    OGA_ALL = json.load(open(OGA_USED, encoding='utf-8'))

# ----------------------------------------------------------------------------------------------------------------
# Sources OpenGameArt / Soundimage : dossier brut -> (page, titre, auteur, licence retenue, vrai enregistrement ?)
# Licence vérifiée sur la page de chaque pack (quand plusieurs licences sont proposées, on retient CC0 ou CC-BY).
OGA = {
    # voix
    'voice-clip-packs-for-visual-novels-and-rpgs': ('Free Voice Clip Packs (Bright Female / Mature Female)', 'cicifyre', 'CC0', True),
    '24-cute-fighting-game-voice-recordings': ('24 cute fighting game voice recordings', 'bart (Bart Kelsey) — voix : sa femme, à l’hélium ; lien opengameart.org demandé', 'CC-BY 3.0', True),
    'female-and-male-alienrobot-vocal-sfx': ('Female and Male Alien/Robot Vocal SFX', 'RUOK', 'CC0', True),
    'monster-battle-sounds': ('Monster Battle Sounds (vocoder)', 'PrettyLobster', 'CC-BY 3.0', True),
    'cyborg-hurt': ('Cyborg hurt', 'Vinrax', 'CC-BY 3.0', True),
    'evil-cyber-laugh': ('Evil cyber laugh', 'AppPro', 'CC0', True),
    'male-gruntyelling-sounds': ('Male grunt/yelling sounds', 'HaelDB', 'CC0', True),
    '15-vocal-male-strainhurtpainjump-sounds': ('15 vocal male strain/hurt/pain/jump sounds', 'qubodup (Iwan Gabovitch)', 'CC0', True),
    '11-male-human-paindeath-sounds': ('11 male human pain/death sounds', 'Michel Baradari (publié par qubodup)', 'CC-BY 3.0', True),
    'pain-sounds-by-emopreben': ('Pain sounds', 'EmoPreben', 'CC0', True),
    'playersounds-1-by-emopreben': ('Playersounds 1', 'EmoPreben', 'CC0', True),
    'grunts-male-death-and-pain': ('Grunts — male death and pain', 'thebardofblasphemy', 'CC0', True),
    'female-hurt-grunts-groans': ('Female hurt grunts / groans', 'AuraVoice (Nocturnal_Vanguard)', 'CC0', True),
    'female-warrior-grunts': ('Female warrior grunts', 'SkyRae', 'CC-BY 3.0', True),
    'female-warrior-cheer': ('Female warrior cheer', 'SkyRae', 'CC0', True),
    'generic-hero-effort-noises': ('Generic hero effort noises (Valiant Genericus)', 'tinsin', 'CC-BY 3.0', True),
    'voice-pack-universal-spurts': ('Voice Pack │ Universal Spurts', 'Alba MacKenna (Alba_Mac)', 'CC-BY 4.0', True),
    'oooooooooooooo': ('Oooooooooooooo', 'AuraVoice (Nocturnal_Vanguard)', 'CC0', True),
    'group-giggling': ('Group giggling', 'AuraVoice (Nocturnal_Vanguard)', 'CC0', True),
    # ambiance
    'free-crowd-cheering-sounds': ('Free Crowd Cheering Sounds', 'Gregor Quendel (www.gregorquendel.com)', 'CC-BY 4.0', True),
    'applause-in-a-large-hall-or-church': ('Applause in a large hall or church', 'eXpl0it3r', 'CC0', True),
    'well-done': ('Well Done (applaudissements)', 'qubodup (Iwan Gabovitch)', 'CC0', True),
    'crowd-shoutingspeaking-ambience': ('Crowd shouting/speaking ambience', 'StarNinjas', 'CC0', True),
    'crickets': ('Crickets', 'dklon', 'CC-BY 3.0', True),
    'ambient-spaceship-hums': ('Ambient spaceship hums (room tone)', 'dklon', 'CC-BY 3.0', True),
    'park-ambiences': ('Park ambiences', 'Thimras', 'CC0', True),
    'amb-morning-sounds-perfect-loop': ('AMB morning sounds (perfect loop)', 'Kresiek The Furry', 'CC0', True),
    # tech
    'robotic-mechanic-step-sounds': ('Robotic/mechanic step sounds', 'Lee Barkovich (Berklee, archive.org Berklee44Barkovich), publié par qubodup', 'CC-BY 3.0', True),
    'metal-footsteps-on-concrete': ('Metal footsteps on concrete', 'Thimras', 'CC0', True),
    'mech-stomp-step-sound': ('Mech stomp step sound', 'hc (d’après un enregistrement d’Iwan « qubodup » Gabovitch)', 'CC0', True),
    'radio-noise-1': ('Radio noise 1 (Uniden SDS100)', 'Kresiek The Furry', 'CC0', True),
    'typing-soundeffect': ('Typing sound effect', 'johndekale', 'CC0', True),
    'mechanical-keyboard-sound': ('Mechanical keyboard sound', 'bluszcz', 'CC-BY 3.0', True),
    '51-ui-sound-effects-buttons-switches-and-clicks': ('51 UI sound effects (buttons, switches and clicks)', 'Kenney (www.kenney.nl)', 'CC0', True),
    'ui-sound-effects-button-clicks-user-feedback-notifications': ('UI sound effects (VCSL / VSCO 2 CE)', 'Robin Lamb (échantillons d’instruments réels VCSL et VSCO 2 CE)', 'CC0', True),
    'kalimba-two-notes': ('Kalimba two notes', 'railkill', 'CC0', True),
    'mystery-sting': ('Mystery sting (steel tongue drum)', 'railkill', 'CC0', True),
    'glass-bell-sounds': ('Glass bell sounds', 'Varkalandar (hjm)', 'CC-BY 3.0', True),
    'machine-shutting-down': ('Machine shutting down', 'Cough-E', 'CC0', True),
    'stepper-motor-pack-1': ('Stepper motor pack 1 (NEMA 17)', 'dklon', 'CC-BY 3.0', True),
    'em-fields-pack-1': ('EM fields pack 1', 'dklon', 'CC-BY 3.0', True),
    'toy-car-motor-loop': ('Toy car motor loop (carte graphique + disque dur)', 'qubodup (Iwan Gabovitch)', 'CC-BY 3.0', True),
    'middle-mouse-click': ('Middle mouse click', '1j01 (Isaiah Odhner)', 'CC0', True),
    'modern-ringtone-chirptone': ('Modern ringtone (chirptone)', 'Zane Little Music', 'CC0', True),
    'click': ('Click', 'qubodup (Iwan Gabovitch), d’après pdsounds.org', 'CC0', True),
    'sound-effects-pack': ('Sound Effects Pack (dossiers Paper, Technology, Ambience : enregistrements)', 'OwlishMedia', 'CC0', True),
    '50-rpg-sound-effects': ('50 RPG sound effects (bruitages enregistrés)', 'Kenney (www.kenney.nl)', 'CC0', True),
    'storm-siren': ('Storm & Siren (enregistrement de terrain, inondations de juin 2013)', 'TinyWorlds', 'CC0', True),
    'space-ship-engine-sounds': ('Space Ship engine sounds (bourdonnement de micro-ondes enregistré, ralenti)', 'Reemax', 'CC-BY 4.0', True),
    'underwater-or-space-engine-rumble': ('underwater or space engine rumble (enregistrement de mer filtré)', 'gmason', 'CC0', True),
    'jet-engine-takeoff': ('Jet Engine Takeoff', 'dklon', 'CC-BY 3.0', True),
}
SI = {'pack': 'Soundimage.org — SFX Household', 'auteur': 'Eric Matyas (www.soundimage.org)',
      'licence': 'Soundimage : libre avec attribution obligatoire (« Sound effects: Eric Matyas, www.soundimage.org »)',
      'url': 'https://soundimage.org/sfx-household/'}

LIC_CC0 = 'CC0 1.0 (domaine public)'


def src_info(src):
    """'bsb:2903' | 'oga:<dossier>/<chemin>' | 'si:<fichier>' -> (chemin, métadonnées)"""
    kind, rest = src.split(':', 1)
    if kind == 'bsb':
        p = os.path.join(RAW, 'bsb', rest + '.flac')
        if not os.path.exists(p):
            p = os.path.join(RAW, 'bsb', rest + '.wav')
        b = BSB[rest]
        real = b.get('Conditions') != 'Computer'
        cond = ', '.join(x for x in [b.get('Conditions') or '', b.get('Realism') or '', b.get('Equipment') or ''] if x)
        return p, dict(source=b['url'], pack='BigSoundBank : « %s » (#%s)' % (b['title'], rest),
                       auteur='Joseph Sardin (BigSoundBank / La Sonothèque)', licence=LIC_CC0,
                       enregistrement_reel=real, _cle='bsb:' + rest, _cond=cond)
    if kind == 'oga':
        d, path = rest.split('/', 1)
        slug = d
        title, auteur, lic, real = OGA[slug]
        lic_full = {'CC0': LIC_CC0, 'CC-BY 3.0': 'CC-BY 3.0', 'CC-BY 4.0': 'CC-BY 4.0'}[lic]
        url = 'https://opengameart.org/content/' + {
            'voice-pack-universal-spurts': 'voice-pack%E2%94%82universal-spurts'}.get(slug, slug)
        return os.path.join(RAW, 'oga_' + d, path), dict(source=url, pack='OpenGameArt : « %s »' % title,
                                                         auteur=auteur, licence=lic_full, enregistrement_reel=real,
                                                         _cle='oga:' + slug)
    if kind == 'si':
        return os.path.join(RAW, 'soundimage_tav', rest), dict(source=SI['url'], pack=SI['pack'], auteur=SI['auteur'],
                                                               licence=SI['licence'], enregistrement_reel=True,
                                                               _cle='si:household')
    raise ValueError(src)


# ----------------------------------------------------------------------------------------------------------------
# Lecture / traitement
def probe(path):
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                         'stream=sample_rate,channels', '-of', 'csv=p=0', path], capture_output=True, text=True)
    sr, ch = [int(x) for x in pr.stdout.strip().split(',')[:2]]
    return sr, ch


_cache = {}


def load48(path):
    """Fichier entier en float32 [ch, n] à 48 kHz (rééchantillonnage soxr haute qualité par ffmpeg)."""
    if path in _cache:
        return _cache[path]
    sr0, ch = probe(path)
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if sr0 != SR:
        cmd += ['-af', 'aresample=%d:resampler=soxr:precision=28' % SR]
    cmd += ['-f', 'f32le', '-acodec', 'pcm_f32le', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    y = np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).T.copy()
    if len(_cache) > 6:
        _cache.clear()
    _cache[path] = (y, sr0)
    return y, sr0


def env_db(m, win=0.005):
    n = max(1, int(SR * win))
    pad = np.pad(m.astype(np.float64) ** 2, (n // 2, n - n // 2 - 1), mode='edge')
    c = np.cumsum(np.insert(pad, 0, 0))
    return 10 * np.log10((c[n:] - c[:-n]) / n + 1e-14)


def events(m, gap=0.15, rise=15.0, drop=40.0):
    env = env_db(m)
    gpk = env.max()
    nz = env[env > -120]
    floor = max(np.percentile(nz, 10) if len(nz) else -120, gpk - 65)
    above = env > max(floor + rise, gpk - 45)
    ev, i, N = [], 0, len(env)
    while i < N:
        if not above[i]:
            i += 1
            continue
        s = i
        while i < N and above[i]:
            i += 1
        ev.append([s, i])
    mg = []
    for s, e in ev:
        if mg and (s - mg[-1][1]) / SR < gap:
            mg[-1][1] = e
        else:
            mg.append([s, e])
    out = []
    for k, (s, e) in enumerate(mg):
        pk = env[s:e].max()
        stop = max(pk - drop, floor + 4)
        nxt = mg[k + 1][0] if k + 1 < len(mg) else N
        j = e
        while j < nxt and env[j] > stop:
            j += 1
        b = s
        lim = max(0, s - int(0.03 * SR))
        while b > lim and env[b] > floor + 3:
            b -= 1
        if (j - b) / SR >= 0.03:
            out.append((b, j))
    return out


def saturation(y):
    """Nombre de paliers d'écrêtage (>= 4 échantillons consécutifs au maximum absolu, si celui-ci est >= 0.99)."""
    a = np.abs(y).max(axis=0)
    pk = a.max()
    if pk < 0.99:
        return 0
    hot = a >= pk * 0.9995
    d = np.diff(np.concatenate([[0], hot.astype(np.int8), [0]]))
    starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
    return int(np.sum((ends - starts) >= 4))


def process(it):
    path, meta = src_info(it['src'])
    y, sr0 = load48(path)
    seg = it.get('seg')
    if 'ev' in it:
        idx, gap = it['ev']
        evs = events(y.mean(axis=0), gap=gap)
        b, e = evs[idx]
        y = y[:, max(0, b - int(0.005 * SR)):min(y.shape[1], e + int(0.02 * SR))]
    elif seg:
        t0, t1 = seg
        y = y[:, int(t0 * SR):(int(t1 * SR) if t1 else None)]
    sat = saturation(y)
    mode = it.get('mode', 'one')  # one = son ponctuel (on enlève les silences) ; amb = ambiance continue
    # canaux
    ch_mode = it.get('ch', 'auto')
    if y.shape[0] > 1:
        side = np.sqrt(np.mean((y[0] - y[1]) ** 2) + 1e-20) / (np.sqrt(np.mean(y.mean(axis=0) ** 2)) + 1e-12)
        if ch_mode == 'mono' or (ch_mode == 'auto' and 20 * np.log10(side + 1e-12) < -30):
            y = y.mean(axis=0, keepdims=True)
        else:
            y = y[:2]
    m = np.abs(y).max(axis=0)
    if mode == 'one':
        env = env_db(y.mean(axis=0) if y.shape[0] == 1 else np.sqrt((y ** 2).mean(axis=0)))
        gpk = env.max()
        nz = env[env > -120]
        floor = np.percentile(nz, 5) if len(nz) else -120
        thr_on = max(gpk - it.get('on_db', 40), floor + 8)
        on = np.argmax(env > thr_on)
        on = max(0, on - int(0.005 * SR))
        thr_off = max(gpk - it.get('off_db', 55), floor + 4)
        idx = np.where(env > thr_off)[0]
        off = min(y.shape[1], idx[-1] + int(0.03 * SR)) if len(idx) else y.shape[1]
        y = y[:, on:off]
    maxlen = it.get('maxlen')
    if maxlen and y.shape[1] > maxlen * SR:
        y = y[:, :int(maxlen * SR)]
    y = y.astype(np.float64)
    fi, fo = int(0.005 * SR), int(it.get('fade_out', 0.010) * SR)
    if mode == 'amb':
        fi = int(0.010 * SR)
    fi, fo = min(fi, y.shape[1] // 4), min(fo, y.shape[1] // 4)
    if fi:
        y[:, :fi] *= np.linspace(0, 1, fi)
    if fo:
        y[:, -fo:] *= np.linspace(1, 0, fo)
    pk = np.abs(y).max()
    if pk <= 0:
        raise RuntimeError('fichier vide : ' + it['out'])
    y = y / pk * PEAK
    out = os.path.join(SFX, it['out'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sf.write(out, y.T, SR, subtype='PCM_16')
    # mesures du fichier produit
    mm = y.mean(axis=0)
    rms = 20 * np.log10(np.sqrt(np.mean(mm ** 2)) + 1e-12)
    e = env_db(mm, 0.05)
    loud = float(np.percentile(e, 95))
    rec = dict(fichier=it['out'], categorie=os.path.dirname(it['out']), tags=list(it.get('tags', [])),
               description=it['desc'], duree_s=round(y.shape[1] / SR, 3), intensite=it.get('int', 'moyenne'))
    if it.get('perso'):
        rec['perso'] = it['perso']
    for k in ('source', 'pack', 'auteur', 'licence', 'enregistrement_reel'):
        rec[k] = meta[k]
    if it.get('optionnel'):
        rec['optionnel'] = True
    if it.get('note'):
        rec['remarque'] = it['note']
    rec['canaux'] = int(y.shape[0])
    rec['_controle'] = dict(rms_db=round(float(rms), 1), niveau95_db=round(loud, 1), paliers_ecretage_source=sat,
                            cle_source=meta['_cle'], morceau=[round(float(seg[0]), 3), round(float(seg[1] or 0), 3)] if seg else None,
                            conditions=meta.get('_cond'))
    return rec


# ----------------------------------------------------------------------------------------------------------------
ITEMS = []


def A(out, src, desc, tags=(), **kw):
    d = dict(out=out, src=src, desc=desc, tags=list(tags))
    d.update(kw)
    ITEMS.append(d)


def bsb(i):
    return 'bsb:' + i


# ================================================ TECH ==========================================================
T = 'tech/'
# --- servomoteurs, moteurs, vérins (robot)
for sid, nom, taille, ang in [('2903', 'servo_gros_20deg_a', 'gros servomoteur Futaba S3003', 20),
                              ('2907', 'servo_gros_45deg_a', 'gros servomoteur Futaba S3003', 45),
                              ('2909', 'servo_gros_90deg_a', 'gros servomoteur Futaba S3003', 90),
                              ('2910', 'servo_gros_90deg_b', 'gros servomoteur Futaba S3003', 90),
                              ('2911', 'servo_gros_180deg_a', 'gros servomoteur Futaba S3003', 180),
                              ('2913', 'servo_gros2_20deg', 'gros servomoteur T2M TS-315', 20),
                              ('2917', 'servo_gros2_45deg', 'gros servomoteur T2M TS-315', 45),
                              ('2919', 'servo_gros2_90deg', 'gros servomoteur T2M TS-315', 90),
                              ('2921', 'servo_gros2_180deg_a', 'gros servomoteur T2M TS-315', 180),
                              ('2922', 'servo_gros2_180deg_b', 'gros servomoteur T2M TS-315', 180),
                              ('2923', 'servo_moyen_20deg', 'servomoteur moyen Multiplex MS-X4', 20),
                              ('2927', 'servo_moyen_45deg', 'servomoteur moyen Multiplex MS-X4', 45),
                              ('2929', 'servo_moyen_90deg', 'servomoteur moyen Multiplex MS-X4', 90),
                              ('2931', 'servo_moyen_180deg_a', 'servomoteur moyen Multiplex MS-X4', 180),
                              ('2932', 'servo_moyen_180deg_b', 'servomoteur moyen Multiplex MS-X4', 180),
                              ('2933', 'servo_petit_20deg', 'petit servomoteur Hitec HS-55', 20),
                              ('2937', 'servo_petit_45deg', 'petit servomoteur Hitec HS-55', 45),
                              ('2939', 'servo_petit_90deg', 'petit servomoteur Hitec HS-55', 90),
                              ('2941', 'servo_petit_180deg_a', 'petit servomoteur Hitec HS-55', 180),
                              ('2942', 'servo_petit_180deg_b', 'petit servomoteur Hitec HS-55', 180)]:
    dur = {20: 'très bref', 45: 'bref', 90: 'court', 180: 'plus long'}[ang]
    A(T + 'servos/%s.wav' % nom, bsb(sid),
      'Vrai %s qui tourne de %d° : petit « bzzz » mécanique d’engrenages, %s. Articulation de robot (tête, bras, doigt).' % (taille, ang, dur),
      ['servomoteur', 'robot', 'articulation', 'mecanique', 'moteur'], int='faible')
for f, n, d in [('nema17_01mm.wav', '01', 'pas fins : sifflement aigu régulier de moteur pas à pas, par à-coups'),
                ('nema17_1mm.wav', '02', 'pas moyens : bourdonnement grinçant par séquences, s’arrête et repart'),
                ('nema17_10mm.wav', '03', 'grands pas : grondement saccadé plus grave')]:
    A(T + 'servos/moteur_pas_a_pas_%s.wav' % n, 'oga:stepper-motor-pack-1/' + f,
      'Vrai moteur pas à pas NEMA 17 enregistré au micro contact : %s. Mécanisme de robot qui vise / se règle.' % d,
      ['moteur', 'pas_a_pas', 'robot', 'visee', 'mecanique'], int='faible')
for sid, n in [('1491', '01'), ('1492', '02'), ('1493', '03')]:
    A(T + 'servos/verin_pneumatique_%s.wav' % n, bsb(sid),
      'Petit vérin pneumatique (tablette de siège) : « pschit » d’air + glissement. Articulation hydraulique de robot.',
      ['pneumatique', 'verin', 'robot', 'articulation', 'air'], int='faible')
for sid, n, d in [('1502', '01', 'ouverture, entendue de l’intérieur'), ('1503', '02', 'fermeture, entendue de l’intérieur'),
                  ('1504', '03', 'ouverture, entendue de l’extérieur'), ('1505', '04', 'fermeture, entendue de l’extérieur')]:
    A(T + 'servos/moteur_electrique_bras_%s.wav' % n, bsb(sid),
      'Moteur électrique de vitre de voiture (%s) : ronronnement de moteur qui force puis s’arrête avec un petit choc. Parfait pour un bras de robot qui se déplie.' % d,
      ['moteur', 'electrique', 'robot', 'bras', 'deploiement'], int='faible')
A(T + 'servos/moteur_portail_ouverture_01.wav', bsb('1125'),
  'Moteur de portail automatique qui ouvre (≈12 s) : démarrage, ronronnement continu, arrêt. Grosse porte de base / trappe.',
  ['moteur', 'portail', 'ouverture', 'base', 'mecanique'], int='faible', mode='amb')
A(T + 'servos/moteur_portail_fermeture_01.wav', bsb('1126'),
  'Moteur de portail automatique qui ferme (≈12 s) : claquement au départ, ronronnement, choc final.',
  ['moteur', 'portail', 'fermeture', 'base', 'mecanique'], int='moyenne', mode='amb')
for sid, n, d in [('1572', '01', 'vissage court'), ('1574', '02', 'vissage raté qui patine'), ('1576', '03', 'dévissage'),
                  ('1578', '04', 'dévissage, plus aigu')]:
    A(T + 'servos/visseuse_%s.wav' % n, bsb(sid),
      'Visseuse électrique, %s : « vrrrrr » de petit moteur. Outil de bras robotique, Sasaki qui bricole.' % d,
      ['visseuse', 'moteur', 'bricolage', 'robot', 'outil'], int='moyenne')
A(T + 'servos/cliquet_01.wav', bsb('1824'), 'Tendeur à cliquet : série de « clic-clic-clic » métalliques réguliers. Mécanisme qui s’arme / se verrouille.',
  ['cliquet', 'mecanique', 'verrouillage', 'armement'], int='faible', seg=(0.4, 5.0))
A(T + 'servos/cliquet_02.wav', bsb('1824'), 'Tendeur à cliquet : quelques clics métalliques plus courts.', ['cliquet', 'mecanique'], int='faible', seg=(5.4, 7.7))
for k, ev in enumerate([0, 2, 3]):
    A(T + 'servos/cle_a_choc_%02d.wav' % (k + 1), bsb('0964'),
      'Clé à choc pneumatique : rafale de « tac-tac-tac » vibrant et métallique. Outil de robot, vissage violent.',
      ['cle_a_choc', 'pneumatique', 'outil', 'robot', 'mecanique'], int='forte', ev=(ev, 0.3))
for f, n, d in [('robot1.wav', '01', 'moteur de robot qui force, grondement court'),
                ('robot2.wav', '02', 'ronflement de moteur avec sifflement'),
                ('robot3.wav', '03', 'à-coup de mécanisme bruyant'),
                ('robot4.wav', '04', 'mécanisme qui tourne et cliquette (≈1,8 s)'),
                ('robotstand.wav', '05', 'gros robot qui se relève / se redresse')]:
    A(T + 'servos/mecanisme_robot_%s.wav' % n, 'oga:robotic-mechanic-step-sounds/x/robotic/' + f,
      'Bruitage de robot de la sonothèque Berklee (Lee Barkovich) : %s. Son très chargé, mécanique et métallique.' % d,
      ['robot', 'mecanique', 'moteur', 'gros_robot'], int='forte')
A(T + 'servos/treuil_electrique_01.wav', bsb('0708'), 'Petit treuil électrique (4x4) : moteur qui tire en continu, grondement mécanique. Câble / grappin de robot.',
  ['treuil', 'moteur', 'cable', 'mecanique'], int='moyenne', seg=(2.0, 12.0), mode='amb')

# --- pas lourds de robot
for k, i in enumerate([1, 3, 5, 7, 9, 11, 13, 16, 19, 22]):
    A(T + 'pas_robot/pas_metal_beton_%02d.wav' % (k + 1), 'oga:metal-footsteps-on-concrete/x/metal_steps_%02d.wav' % i,
      'Pas d’un pied métallique sur du béton (vrai enregistrement) : impact sec et métallique avec petit tintement. Pas de robot / de Metallix.',
      ['pas', 'robot', 'metal', 'beton', 'metallix'], int='moyenne')
for f, n, d in [('robotstep1.wav', '01', 'gros pas lourd avec grondement'), ('robotstep2.wav', '02', 'gros pas lourd métallique'),
                ('robotstep3.wav', '03', 'pas lourd plus court'), ('robotstep4.wav', '04', 'pas lourd sourd')]:
    A(T + 'pas_robot/pas_robot_lourd_%s.wav' % n, 'oga:robotic-mechanic-step-sounds/x/robotic/' + f,
      'Pas de gros robot (sonothèque Berklee, Lee Barkovich) : %s, avec bruit de mécanique.' % d,
      ['pas', 'robot', 'lourd', 'metallix', 'gros_robot'], int='forte')
A(T + 'pas_robot/robot_ecrase_sol_01.wav', 'oga:robotic-mechanic-step-sounds/x/robotic/robotstomp.wav',
  'Gros robot qui écrase le sol (stomp) : impact lourd + mécanique qui grince (≈1,6 s).', ['pas', 'robot', 'stomp', 'atterrissage', 'lourd'], int='forte')

# --- propulseurs / réacteurs (vrais souffles de gaz et d'air)
A(T + 'propulseurs/chalumeau_allumage_01.wav', bsb('0930'), 'Chalumeau à gaz : clic d’allumage piézo puis « fwoosh » de flamme qui s’établit. Démarrage de propulseur.',
  ['propulseur', 'reacteur', 'allumage', 'demarrage', 'flamme', 'gaz'], int='moyenne', seg=(2.0, 7.0))
A(T + 'propulseurs/chalumeau_continu_01.wav', bsb('0930'), 'Chalumeau à gaz allumé : souffle de flamme continu (10 s, à boucler). Propulseur qui tourne.',
  ['propulseur', 'reacteur', 'continu', 'boucle', 'flamme', 'gaz'], int='moyenne', seg=(12.0, 22.0), mode='amb')
A(T + 'propulseurs/chalumeau_arret_01.wav', bsb('0930'), 'Chalumeau à gaz : flamme puis coupure (le souffle s’éteint). Arrêt de propulseur.',
  ['propulseur', 'reacteur', 'arret', 'flamme', 'gaz'], int='moyenne', seg=(32.5, 37.28))
A(T + 'propulseurs/chalumeau_continu_02.wav', bsb('0931'), 'Chalumeau qui chauffe un tube de cuivre : souffle de flamme continu et doux (10 s).',
  ['propulseur', 'continu', 'boucle', 'flamme', 'gaz', 'doux'], int='faible', seg=(6.0, 16.0), mode='amb')
A(T + 'propulseurs/chalumeau_oxy_allumage_01.wav', bsb('0932'), 'Chalumeau oxyacétylénique : allumage brutal, gros « pouf » puis rugissement de flamme. Allumage de réacteur.',
  ['propulseur', 'reacteur', 'allumage', 'demarrage', 'flamme', 'puissant'], int='forte', seg=(1.3, 6.0))
A(T + 'propulseurs/chalumeau_oxy_continu_01.wav', bsb('0932'), 'Chalumeau oxyacétylénique allumé : sifflement de flamme dure et continue (10 s). Réacteur qui tourne.',
  ['propulseur', 'reacteur', 'continu', 'boucle', 'flamme'], int='moyenne', seg=(8.0, 18.0), mode='amb')
A(T + 'propulseurs/chalumeau_oxy_arret_01.wav', bsb('0932'), 'Chalumeau oxyacétylénique : fin de flamme et coupure.',
  ['propulseur', 'reacteur', 'arret', 'flamme'], int='moyenne', seg=(36.0, 41.25))
A(T + 'propulseurs/bruleur_gaz_demarrage_01.wav', bsb('0203'), 'Chaudière à gaz : allumage du brûleur (« woumf ») puis ventilateur qui monte. Démarrage de moteur / réacteur sourd.',
  ['propulseur', 'demarrage', 'bruleur', 'gaz', 'ventilateur'], int='moyenne', seg=(0.0, 9.0))
A(T + 'propulseurs/bruleur_gaz_continu_01.wav', bsb('0203'), 'Chaudière à gaz en marche : souffle et ronronnement continus (10 s).',
  ['propulseur', 'continu', 'boucle', 'bruleur'], int='faible', seg=(12.0, 22.0), mode='amb')
A(T + 'propulseurs/gaz_allumage_01.wav', bsb('0057'), 'Gazinière : clic-clic d’allumage piézo puis « pouf » de gaz qui s’enflamme. Petit propulseur qui s’allume.',
  ['allumage', 'gaz', 'flamme', 'clic', 'propulseur'], int='faible', seg=(1.8, 6.5))
for k, ev in enumerate([0, 1, 5, 7, 9, 10]):
    A(T + 'propulseurs/jet_air_comprime_%02d.wav' % (k + 1), bsb('0747'),
      'Soufflette à air comprimé : jet d’air puissant (« pshhhh »). Poussée de propulseur, jet de dash, retro-fusée.',
      ['propulseur', 'jet', 'air', 'poussee', 'dash'], int='moyenne', ev=(ev, 0.3))
for k, ev in enumerate([1, 2, 6]):
    A(T + 'propulseurs/jet_air_comprime_%02d.wav' % (k + 7), bsb('0748'),
      'Soufflette à air comprimé sur une pièce d’aluminium : jet d’air sifflant. Poussée de propulseur.',
      ['propulseur', 'jet', 'air', 'poussee'], int='moyenne', ev=(ev, 0.3))
A(T + 'propulseurs/fuite_air_continu_01.wav', bsb('1486'), 'Fuite d’air (pneu crevé) : sifflement d’air fort et continu (8 s). Réacteur / propulseur continu, fuite de pression.',
  ['propulseur', 'continu', 'air', 'sifflement', 'boucle'], int='forte', seg=(2.0, 10.0), mode='amb')
A(T + 'propulseurs/vapeur_sifflement_01.wav', bsb('0227'), 'Échappement de vapeur de locomotive : grand « pschhhh » sifflant. Décompression, purge de réacteur.',
  ['vapeur', 'sifflement', 'decompression', 'propulseur'], int='forte')
A(T + 'propulseurs/vapeur_sifflement_02.wav', bsb('0228'), 'Échappement de vapeur de locomotive, plus long : sifflement puissant.',
  ['vapeur', 'sifflement', 'decompression', 'propulseur'], int='forte')
A(T + 'propulseurs/turbine_demarrage_01.wav', bsb('2680'), 'Sèche-cheveux qui démarre : la soufflerie monte en régime. Petite turbine / réacteur qui démarre.',
  ['turbine', 'demarrage', 'soufflerie', 'propulseur'], int='moyenne', seg=(0.0, 7.0))
A(T + 'propulseurs/turbine_arret_01.wav', bsb('2680'), 'Sèche-cheveux à la 2e vitesse puis arrêt : la soufflerie redescend.',
  ['turbine', 'arret', 'soufflerie', 'propulseur'], int='moyenne', seg=(20.5, 28.0))
A(T + 'propulseurs/turbine_continu_01.wav', bsb('0662'), 'Sèche-cheveux à fond : souffle de turbine continu (10 s). Réacteur dorsal / jetpack qui tourne.',
  ['turbine', 'continu', 'boucle', 'soufflerie', 'propulseur'], int='moyenne', seg=(5.0, 15.0), mode='amb')
A(T + 'propulseurs/meche_qui_crepite_01.wav', bsb('1306'), 'Mèche lente qui brûle : grésillement d’étincelles continu. Petit propulseur / fusée qui fuse, compte à rebours.',
  ['meche', 'crepitement', 'etincelles', 'fusee'], int='faible', seg=(1.6, 10.4), mode='amb')
A(T + 'propulseurs/cierge_magique_continu_01.wav', bsb('1278'), 'Cierge magique qui brûle : crépitement d’étincelles serré et continu (10 s). Moteur-fusée miniature, étincelles d’énergie.',
  ['etincelles', 'crepitement', 'continu', 'fusee', 'boucle'], int='faible', seg=(5.0, 15.0), mode='amb')
A(T + 'propulseurs/compresseur_continu_01.wav', bsb('1487'), 'Petit compresseur d’air électrique en charge : ronflement mécanique fort et continu (10 s). Moteur de machine / de robot.',
  ['compresseur', 'moteur', 'continu', 'machine', 'boucle'], int='forte', seg=(5.0, 15.0), mode='amb')

# --- lasers, rayons, énergie (bruitages réels : ressorts frappés façon blaster, arcs électriques, transformateurs)
for k, sid in enumerate(['1758', '1759', '1760', '1761']):
    A(T + 'lasers/blaster_ressort_%02d.wav' % (k + 1), bsb(sid),
      'Tir de « blaster » façon Star Wars, fait en vrai bruitage (câble / ressort tendu frappé) : « piou » métallique qui file. Tir laser.',
      ['laser', 'tir', 'blaster', 'rayon', 'piou'], int='moyenne')
for k, ev in enumerate([0, 3, 4, 7, 8, 11, 12, 13]):
    A(T + 'lasers/blaster_ressort_%02d.wav' % (k + 5), bsb('0614'),
      'Tir de « blaster » façon Star Wars, bruitage réel (ressort/câble frappé) : « piou » métallique. Tir laser.',
      ['laser', 'tir', 'blaster', 'rayon', 'piou'], int='moyenne', ev=(ev, 0.3))
A(T + 'lasers/ressort_slinky_01.wav', bsb('0633'), 'Ressort métallique (Slinky) qu’on agite : vibrations métalliques qui « chantent » (≈6,5 s). Rayon d’énergie, champ de force, téléporteur.',
  ['laser', 'rayon', 'energie', 'ressort', 'champ_de_force'], int='moyenne', seg=(0.1, 6.8))
A(T + 'lasers/ressort_slinky_02.wav', bsb('0633'), 'Ressort métallique (Slinky), seconde prise : vibrations métalliques (≈4 s).',
  ['laser', 'rayon', 'energie', 'ressort'], int='moyenne', seg=(6.9, 11.34))
for k, ev in enumerate([0, 1, 4, 6]):
    A(T + 'lasers/grand_ressort_tension_%02d.wav' % (k + 1), bsb('0206'),
      'Gros ressort qu’on tend et relâche : grincement et vibration métallique grave. Canon d’énergie qui se charge, mécanisme sous tension.',
      ['ressort', 'tension', 'charge', 'metal', 'canon'], int='moyenne', ev=(ev, 1.0))
for k, ev in enumerate([5, 11, 14]):
    A(T + 'lasers/decharge_electrique_hp_%02d.wav' % (k + 1), bsb('0134'),
      'Décharge électrique dans un haut-parleur (appareils branchés sur le même circuit) : « bzzt » électrique sale. Rayon qui touche, court-circuit, électrocution légère.',
      ['electrique', 'decharge', 'bzzt', 'court_circuit', 'energie'], int='moyenne', ev=(ev, 0.15))
for k, ev in enumerate([0, 1, 2, 3]):
    A(T + 'lasers/soudure_arc_%02d.wav' % (k + 1), bsb('0952'),
      'Soudure à l’arc (MIG) : grésillement électrique crépitant (≈1 s). Rayon d’énergie qui brûle, arc électrique.',
      ['arc_electrique', 'soudure', 'crepitement', 'rayon', 'energie'], int='moyenne', ev=(ev, 0.3))
A(T + 'lasers/soudure_arc_continu_01.wav', bsb('0950'), 'Longue soudure à l’arc : crépitement électrique continu (10 s). Rayon laser maintenu, faisceau.',
  ['arc_electrique', 'soudure', 'continu', 'rayon', 'faisceau', 'boucle'], int='moyenne', seg=(2.0, 12.0), mode='amb')
A(T + 'lasers/bourdonnement_transfo_ht_01.wav', bsb('2437'), 'Transformateur haute tension : bourdonnement électrique grave et puissant (50 Hz et harmoniques), continu. Canon d’énergie chargé, générateur.',
  ['bourdonnement', 'electrique', 'transformateur', 'charge', 'energie', 'boucle'], int='forte', seg=(1.0, 9.0), mode='amb')
A(T + 'lasers/bourdonnement_transfo_02.wav', bsb('0086'), 'Transformateur électrique : bourdonnement grave (≈2,4 s). Machine sous tension.',
  ['bourdonnement', 'electrique', 'transformateur', 'energie'], int='moyenne', mode='amb')

# --- scan / balayage
A(T + 'scan/scanner_rapide_01.wav', bsb('1414'), 'Scanner de bureau, aperçu rapide : chariot qui part, balaye et revient (moteur pas à pas). Scan rapide de Metallix.',
  ['scan', 'balayage', 'scanner', 'moteur'], int='faible')
A(T + 'scan/scanner_lent_01.wav', bsb('1415'), 'Scanner de bureau, scan lent : longue montée du chariot en grésillant (≈16 s). Analyse lente / copie des capacités.',
  ['scan', 'balayage', 'scanner', 'analyse', 'copie'], int='faible')
for k, sid in enumerate(['2617', '2618', '2619', '2620', '2621', '2622', '2623', '2624', '2625', '2626']):
    A(T + 'scan/balayage_radio_%02d.wav' % (k + 1), bsb(sid),
      'Balayage manuel d’un tuner radio : souffle, bouts de voix/musique et sifflements qui défilent. Recherche de signal, piratage de fréquence.',
      ['scan', 'balayage', 'radio', 'frequence', 'signal', 'piratage'], int='faible',
      note='Contient de courts bouts de radio (voix / musique) inintelligibles.')
A(T + 'scan/imprimante_jet_encre_01.wav', bsb('0169'), 'Imprimante à jet d’encre : chariot qui va-et-vient par saccades (10 s). Balayage mécanique, machine qui travaille.',
  ['scan', 'balayage', 'imprimante', 'machine', 'mecanique'], int='faible', seg=(2.0, 12.0), mode='amb')

# --- glitch / données corrompues / interférences
for k, (sid, s) in enumerate([('0774', (0.0, 7.0)), ('0774', (7.0, 14.0)), ('0484', (0.0, 8.0)), ('0484', (8.0, 16.0))]):
    A(T + 'glitch/interference_gsm_%02d.wav' % (k + 1), bsb(sid),
      'Vraie interférence de téléphone portable dans un ampli (« titititit-brrr » numérique). Piratage, données corrompues, signal brouillé.',
      ['glitch', 'interference', 'gsm', 'piratage', 'numerique', 'donnees_corrompues'], int='moyenne', seg=s, mode='amb')
for k, sid in enumerate(['2510', '2511', '2512', '2513', '2514', '2515']):
    A(T + 'glitch/interference_hf_%02d.wav' % (k + 1), bsb(sid),
      'Interférence entre deux systèmes audio sans fil (HF) : craquements, souffle et coupures. Écran qui bug, transmission piratée.',
      ['glitch', 'interference', 'radio', 'coupure', 'bug', 'neige_tele_substitut'], int='moyenne', mode='amb')
for k, (f, s) in enumerate([('EM Fields 01.WAV', (0.0, 12.0)), ('EM Fields 02.WAV', (0.0, 12.0)), ('EM Fields 03.wav', (0.0, 12.0)),
                            ('EM Fields 04.WAV', (0.0, 12.0)), ('EM Fields 05.WAV', (1.0, 12.0)), ('EM Fields 06.WAV', (0.0, 12.0)),
                            ('EM Fields 07.WAV', (3.0, 15.0))]):
    A(T + 'glitch/champ_electromagnetique_%02d.wav' % (k + 1), 'oga:em-fields-pack-1/em_fields_pack_1/' + f,
      'Champ électromagnétique d’appareils électroniques capté avec une sonde EM : bourdonnements, bips et grésillements numériques bizarres. Données qui transitent, piratage, IA qui calcule.',
      ['glitch', 'electromagnetique', 'numerique', 'piratage', 'donnees', 'bourdonnement'], int='faible', seg=s, mode='amb')
for k, sid in enumerate(['2143', '2144', '2145', '2146']):
    A(T + 'glitch/ampoule_clignote_%02d.wav' % (k + 1), bsb(sid),
      'Ampoule à filament défectueuse qui clignote : petit grésillement électrique. Lumière qui saute, coupure, bug.',
      ['glitch', 'electrique', 'ampoule', 'clignote', 'coupure'], int='faible')
A(T + 'glitch/modem_connexion_01.wav', bsb('0158'), 'Vrai modem 56k qui se connecte : tonalités, sifflements et chuintements de négociation (≈18 s). Piratage, connexion au serveur.',
  ['modem', 'connexion', 'piratage', 'donnees', 'internet', 'hacker'], int='moyenne', mode='amb')
A(T + 'glitch/modem_connexion_02.wav', bsb('0156'), 'Vrai modem 56k, autre connexion : tonalités et crissements numériques (16 s).',
  ['modem', 'connexion', 'piratage', 'donnees', 'internet', 'hacker'], int='moyenne', seg=(0.0, 16.0), mode='amb')
for k, sid in enumerate(['3139', '3140']):
    A(T + 'glitch/larsen_megaphone_%02d.wav' % (k + 1), bsb(sid), 'Larsen dans un mégaphone électrique : sifflement strident qui part tout seul. Prise de contrôle des haut-parleurs, signal qui sature.',
      ['larsen', 'sifflement', 'megaphone', 'strident', 'piratage'], int='forte')
for k, sid in enumerate(['3579', '3586']):
    A(T + 'glitch/larsen_aigu_%02d.wav' % (k + 1), bsb(sid), 'Larsen (accrochage micro / haut-parleur) aigu : sifflement électroacoustique strident.',
      ['larsen', 'sifflement', 'strident', 'aigu'], int='forte')

# --- radio / parasites
for k, sid in enumerate(['0310', '0311', '0312', '0313']):
    A(T + 'radio/parasites_radio_%02d.wav' % (k + 1), bsb(sid),
      'Parasites de radio (passage d’un canal à l’autre) : craquements et souffle. Transmission brouillée.',
      ['radio', 'parasites', 'craquement', 'souffle', 'transmission'], int='moyenne', mode='amb')
A(T + 'radio/bruit_radio_scanner_01.wav', 'oga:radio-noise-1/radio_noise_loop.wav',
  'Vrai bruit de radio capté sur un scanner Uniden SDS100 : souffle grésillant avec craquements (son étroit, « téléphone »). Peut remplacer une neige de télé lointaine.',
  ['radio', 'parasites', 'souffle', 'neige_tele_substitut', 'boucle'], int='moyenne', seg=(0.0, 20.0), mode='amb')
for k, ev in enumerate([0, 2, 4]):
    A(T + 'radio/talkie_allumage_%02d.wav' % (k + 1), bsb('0589'), 'Talkie-walkie Midland qu’on allume : petit bip + souffle bref.',
      ['radio', 'talkie', 'allumage', 'bip'], int='faible', ev=(ev, 0.15))
A(T + 'radio/talkie_conversation_fond_01.wav', bsb('0591'), 'Fond de conversation sur talkie-walkie : souffle, déclics et voix lointaines inintelligibles (10 s).',
  ['radio', 'talkie', 'transmission', 'voix_lointaine'], int='faible', seg=(0.0, 10.0), mode='amb')

# --- clavier, souris, interrupteurs
for nom, sid, s, d in [('clavier_bureau_01', '0229', (2, 10), 'clavier de bureau, frappe normale'),
                       ('clavier_bureau_02', '0229', (15, 23), 'clavier de bureau, frappe normale'),
                       ('clavier_rapide_01', '1724', (2, 8), 'frappe rapide (clavier Raspberry Pi)'),
                       ('clavier_rapide_02', '1731', (5, 11), 'frappe rapide (clavier iMac)'),
                       ('clavier_rapide_03', '1734', (10, 16), 'frappe très rapide de hacker'),
                       ('clavier_rapide_04', '1734', (30, 36), 'frappe très rapide de hacker'),
                       ('clavier_lent_01', '1726', (2, 9), 'frappe lente (MacBook)'),
                       ('clavier_lent_02', '1728', (3, 10), 'frappe lente (MacBook Pro)'),
                       ('clavier_lent_03', '1733', (5, 12), 'frappe lente, touches espacées')]:
    A(T + 'clavier/%s.wav' % nom, bsb(sid), 'Vrai clavier d’ordinateur : %s.' % d,
      ['clavier', 'frappe', 'ordinateur', 'hacker', 'typing'], int='faible', seg=s, mode='amb')
A(T + 'clavier/clavier_portable_01.wav', 'oga:typing-soundeffect/typing_0.ogg', 'Quelqu’un tape sur un ordinateur portable (5 s), clavier plat et doux.',
  ['clavier', 'frappe', 'portable', 'typing'], int='faible', mode='amb')
for k, f in enumerate(['keyboard01_0.ogg', 'keyboard02_0.ogg']):
    A(T + 'clavier/clavier_mecanique_%02d.wav' % (k + 1), 'oga:mechanical-keyboard-sound/' + f, 'Clavier mécanique : quelques frappes claquantes.',
      ['clavier', 'mecanique', 'frappe', 'typing'], int='faible')
for nom, src, kw, d in [('souris_double_clic_01', bsb('0029'), dict(ev=(0, 0.15)), 'double-clic de souris'),
                        ('souris_clic_01', bsb('0029'), dict(ev=(1, 0.15)), 'clic de souris'),
                        ('souris_clic_02', bsb('1735'), {}, 'clic simple (souris Raspberry Pi)'),
                        ('souris_double_clic_02', bsb('1736'), {}, 'double-clic (souris Raspberry Pi)'),
                        ('souris_double_clic_03', bsb('1737'), {}, 'double-clic (souris Raspberry Pi)'),
                        ('souris_clic_03', bsb('1742'), {}, 'clic sur une Magic Mouse'),
                        ('souris_double_clic_04', bsb('1743'), {}, 'double-clic sur une Magic Mouse'),
                        ('pave_tactile_clic_01', bsb('1738'), {}, 'clic de pavé tactile (MacBook Pro)'),
                        ('pave_tactile_clic_02', bsb('1740'), {}, 'clic de pavé tactile (MacBook)'),
                        ('pave_tactile_double_clic_01', bsb('1739'), {}, 'double-clic de pavé tactile'),
                        ('souris_molette_clic_01', 'oga:middle-mouse-click/middle-click-press.wav', {}, 'clic de molette, appui'),
                        ('souris_molette_clic_02', 'oga:middle-mouse-click/middle-click-release.wav', {}, 'clic de molette, relâchement')]:
    A(T + 'clavier/%s.wav' % nom, src, 'Vraie souris / pavé tactile : %s.' % d, ['souris', 'clic', 'ordinateur', 'interface'], int='faible', **kw)
A(T + 'clavier/clic_bouton_01.wav', 'oga:click/click.wav', 'Petit clic sec de bouton (enregistrement pdsounds).', ['clic', 'bouton', 'interface'], int='faible')
for k, f in enumerate(['switch1', 'switch4', 'switch7', 'switch12', 'switch17', 'switch22', 'switch27', 'switch33', 'click1', 'click4', 'rollover2', 'rollover6']):
    A(T + 'clavier/bouton_interface_%02d.wav' % (k + 1), 'oga:51-ui-sound-effects-buttons-switches-and-clicks/UI_SFX_Set/%s.wav' % f,
      'Vrai petit interrupteur / bouton enregistré (pack « organique » de Kenney) : clic court. Bouton d’interface, validation.',
      ['bouton', 'interrupteur', 'clic', 'interface', 'ui'], int='faible')
for nom, sid, kw, d in [('interrupteur_maison_01', '0026', dict(ev=(1, 0.15)), 'interrupteur mural'),
                        ('interrupteur_maison_02', '0026', dict(ev=(3, 0.15)), 'interrupteur mural'),
                        ('interrupteur_lampe_01', '0036', dict(ev=(0, 0.15)), 'interrupteur de lampe de bureau'),
                        ('interrupteur_multiprise_01', '0027', dict(ev=(1, 0.15)), 'interrupteur de multiprise'),
                        ('interrupteur_micro_01', '2026', {}, 'micro qu’on allume'),
                        ('interrupteur_micro_02', '2027', {}, 'micro qu’on allume'),
                        ('interrupteur_micro_03', '2028', {}, 'micro qu’on allume'),
                        ('stylo_clic_01', '0613', dict(ev=(0, 0.15)), 'stylo à bille qu’on clique'),
                        ('stylo_clic_02', '0613', dict(ev=(2, 0.15)), 'stylo à bille qu’on clique')]:
    A(T + 'clavier/%s.wav' % nom, bsb(sid), 'Vrai %s : clic net.' % d, ['interrupteur', 'clic', 'bouton'], int='faible', **kw)
for nom, f in [('interrupteur_lampe_02', 'Lamp-Switch_On.mp3'), ('interrupteur_lampe_03', 'Lamp-Switch_Off.mp3')]:
    A(T + 'clavier/%s.wav' % nom, 'si:' + f, 'Interrupteur de lampe (bruitage réel Soundimage) : petit clic.', ['interrupteur', 'clic', 'lampe'], int='faible')

# --- bips, erreurs, accès refusé
for k, sid in enumerate(['2254', '2255']):
    A(T + 'bips/bip_montre_%02d.wav' % (k + 1), bsb(sid), 'Bip d’une vraie montre digitale (enregistré au micro) : bip court et aigu. Validation, notification discrète.',
      ['bip', 'montre', 'notification', 'court'], int='faible')
for k, ev in enumerate([0, 4, 6]):
    A(T + 'bips/bip_appareil_%02d.wav' % (k + 1), bsb('0760'), 'Bip d’un vrai appareil de mesure électronique (marche/arrêt) : bip électronique court.',
      ['bip', 'appareil', 'electronique', 'marche_arret'], int='faible', ev=(ev, 0.15))
for k, ev in enumerate([0, 3, 5]):
    A(T + 'bips/bip_onduleur_%02d.wav' % (k + 1), bsb('1030'), 'Bip d’alarme d’un vrai onduleur (coupure de courant) : bip électronique insistant. Erreur système, batterie faible.',
      ['bip', 'erreur', 'alarme', 'onduleur', 'coupure_courant'], int='moyenne', ev=(ev, 0.15))
A(T + 'bips/bip_detecteur_co_01.wav', bsb('0925'), 'Série de 4 bips d’un vrai détecteur de monoxyde de carbone. Alerte, erreur répétée.',
  ['bip', 'alerte', 'detecteur', 'erreur'], int='forte', ev=(0, 0.3))
A(T + 'bips/bip_avertisseur_voiture_01.wav', bsb('0096'), 'Bip d’avertissement de voiture (phares restés allumés) : bips répétés. Avertissement, oubli.',
  ['bip', 'avertissement', 'voiture', 'repete'], int='moyenne', seg=(0.2, 2.3))
for k, ev in enumerate([0, 1, 2, 3]):
    A(T + 'bips/bip_touche_talkie_%02d.wav' % (k + 1), bsb('0590'), 'Bip de touche d’un talkie-walkie : bip court de clavier électronique. Saisie de code.',
      ['bip', 'touche', 'code', 'clavier', 'saisie'], int='faible', ev=(ev, 0.15))
for k, sid in enumerate(['1583', '1584', '1585', '1586', '1587']):
    A(T + 'bips/acces_refuse_buzzer_%02d.wav' % (k + 1), bsb(sid),
      'Vrai petit buzzer 12 V : « bzzzt » électrique rauque. ACCÈS REFUSÉ / PERMISSION REFUSÉE, mauvaise réponse.',
      ['acces_refuse', 'buzzer', 'erreur', 'refus', 'mauvaise_reponse'], int='forte', maxlen=2.0)
for k, sid in enumerate(['1682', '1683', '1686']):
    A(T + 'bips/erreur_buzz_jeu_%02d.wav' % (k + 1), bsb(sid),
      'Buzzer du jeu « Docteur Maboul » (Operation) quand on touche le bord : « bzzzzz » électrique. Erreur, raté, accès refusé comique.',
      ['erreur', 'buzzer', 'acces_refuse', 'rate', 'comique'], int='forte')
for k, sid in enumerate(['3442', '3443', '3444']):
    A(T + 'bips/gache_electrique_%02d.wav' % (k + 1), bsb(sid),
      'Gâche électrique de porte qui se déverrouille : bourdonnement électrique « bzzz ». Accès autorisé, porte sécurisée qui s’ouvre.',
      ['acces_autorise', 'porte', 'deverrouillage', 'buzz', 'securite'], int='moyenne')
for k, sid in enumerate(['2373', '2374', '2375']):
    A(T + 'bips/sonnerie_interphone_%02d.wav' % (k + 1), bsb(sid), 'Sonnerie d’interphone d’appartement : « drrriing » électrique court.',
      ['sonnerie', 'interphone', 'appel', 'notification'], int='moyenne')
A(T + 'bips/buzzer_continu_grave_01.wav', bsb('0593'), 'Buzzer de talkie-walkie posé sur une table : bourdonnement grave continu.',
  ['buzzer', 'continu', 'grave', 'erreur'], int='moyenne', mode='amb')
A(T + 'bips/buzzer_continu_aigu_01.wav', bsb('0594'), 'Buzzer de talkie-walkie posé sur une table : bourdonnement aigu continu.',
  ['buzzer', 'continu', 'aigu', 'erreur'], int='moyenne', mode='amb')
for k, f in enumerate(['negative_sound.wav', 'negative_sound2.wav']):
    A(T + 'bips/erreur_instrument_%02d.wav' % (k + 1), 'oga:ui-sound-effects-button-clicks-user-feedback-notifications/ui_wav/ui_wav/' + f,
      'Son « négatif » fait avec un échantillon d’instrument réel (bibliothèques VCSL / VSCO) : note qui retombe. Erreur douce, refus.',
      ['erreur', 'refus', 'interface', 'instrument'], int='faible')

# --- alarmes, sirènes
for k, (sid, s) in enumerate([('0268', None), ('0269', None), ('2249', (0.0, 8.0)), ('2250', None)]):
    A(T + 'alarmes/alarme_incendie_%02d.wav' % (k + 1), bsb(sid),
      'Vraie alarme incendie d’établissement (lycée, collège) : sonnerie électronique stridente. Alerte générale, intrusion.',
      ['alarme', 'incendie', 'alerte', 'strident', 'intrusion'], int='forte', seg=s, mode='amb' if s else 'one')
for k, (sid, s) in enumerate([('3411', None), ('3412', None), ('3413', (0.0, 10.0))]):
    A(T + 'alarmes/alarme_evacuation_%02d.wav' % (k + 1), bsb(sid),
      'Vraie sirène d’évacuation d’une salle de concert (déclenchée par un problème électrique) : tonalité d’alarme. Évacuation, serveur attaqué.',
      ['alarme', 'evacuation', 'sirene', 'alerte'], int='forte', seg=s, mode='amb' if s else 'one')
for k, (sid, s) in enumerate([('1592', None), ('1593', None), ('1996', (0.0, 7.0))]):
    A(T + 'alarmes/alarme_piezo_%02d.wav' % (k + 1), bsb(sid), 'Vraie alarme électronique piézo : bips perçants rapides. L’alarme de Sasaki, système d’alerte.',
      ['alarme', 'piezo', 'bip', 'strident', 'alerte'], int='forte', seg=s, mode='amb' if s else 'one')
A(T + 'alarmes/detecteur_fumee_01.wav', bsb('0800'), 'Vrai détecteur de fumée : 3 bips aigus forts.', ['alarme', 'detecteur', 'fumee', 'bip'], int='forte', seg=(0.0, 3.3))
A(T + 'alarmes/alarme_montre_01.wav', bsb('2256'), 'Alarme de montre digitale : bips répétés (≈3,5 s). Réveil, minuteur.', ['alarme', 'montre', 'reveil', 'bip'], int='moyenne', seg=(0.0, 3.6))
A(T + 'alarmes/sirene_alerte_nationale_01.wav', bsb('3257'), 'Sirène d’alerte nationale (« sirène du premier mercredi du mois ») enregistrée en extérieur : montée de sirène lointaine et puissante. Alerte, attaque.',
  ['sirene', 'alerte', 'exterieur', 'attaque', 'ville'], int='forte', seg=(0.0, 30.0), mode='amb')
A(T + 'alarmes/sirene_alerte_test_01.wav', bsb('3258'), 'Sirène d’alerte nationale, essai : son modulé qui monte et descend (25 s).',
  ['sirene', 'alerte', 'exterieur', 'modulee'], int='forte', seg=(0.0, 25.0), mode='amb')
A(T + 'alarmes/sirene_fin_alerte_01.wav', bsb('3260'), 'Sirène de fin d’alerte : son continu (20 s).', ['sirene', 'fin_alerte', 'continu'], int='forte', seg=(0.0, 20.0), mode='amb')
A(T + 'alarmes/sirene_gendarmerie_01.wav', bsb('0886'), 'Sirène deux tons de gendarmerie enregistrée dehors (≈20 s).', ['sirene', 'police', 'gendarmerie', 'deux_tons'], int='forte', mode='amb')
A(T + 'alarmes/sirene_pompiers_01.wav', bsb('2731'), 'Sirène d’un gros camion de la Sécurité civile (20 s).', ['sirene', 'pompiers', 'camion'], int='forte', seg=(40.0, 60.0), mode='amb')
A(T + 'alarmes/sonnerie_passage_a_niveau_01.wav', bsb('0899'), 'Sonnerie mécanique de passage à niveau (≈3 s).', ['alarme', 'sonnerie', 'mecanique', 'passage_a_niveau'], int='forte')
A(T + 'alarmes/sonnerie_passage_a_niveau_02.wav', bsb('1064'), 'Sonnerie mécanique de passage à niveau + barrière qui se ferme (≈16 s).', ['alarme', 'sonnerie', 'mecanique', 'barriere'], int='forte', mode='amb')

# --- notifications courtes (instruments et objets réels ; PAS le son de Discord)
for nom, src, d, kw in [
        ('ding_metallophone_01', bsb('1399'), 'note de métallophone (sol) qui résonne : « ding » d’idée de dessin animé', {}),
        ('jingle_metallophone_01', bsb('3067'), 'trois notes de métallophone (do-sol-mi) : petit jingle', {}),
        ('clochette_comptoir_01', bsb('0479'), 'sonnette de comptoir d’hôtel en métal : « ding ! » clair', {}),
        ('clochette_comptoir_02', bsb('2530'), 'sonnette de comptoir : « ding ! »', {}),
        ('clochette_comptoir_double_01', bsb('2533'), 'sonnette de comptoir frappée deux fois : « ding-ding ! »', {}),
        ('ding_machine_a_ecrire_01', bsb('2844'), 'clochette de fin de ligne de machine à écrire : « ting » métallique', {}),
        ('ding_machine_a_ecrire_02', bsb('2845'), 'clochette de machine à écrire : « ting »', {}),
        ('cloche_bronze_01', bsb('2703'), 'petite cloche de bronze', {}),
        ('cloche_bronze_02', bsb('2705'), 'petite cloche de bronze, autre frappe', {}),
        ('cloche_bronze_03', bsb('2707'), 'petite cloche de bronze, plus brève', {}),
        ('ding_micro_ondes_01', bsb('1631'), 'sonnette de vrai four à micro-ondes : « ding ! » mécanique', {}),
        ('tintement_verres_01', bsb('1323'), 'deux verres qui trinquent : « tink » cristallin', {}),
        ('tintement_verres_02', bsb('1325'), 'deux petits verres à vin qui trinquent : « tink »', {}),
        ('tintement_verres_03', bsb('1328'), 'deux verres à vin rouge qui trinquent', {}),
        ('tintement_verres_04', bsb('1335'), 'deux flûtes à champagne qui trinquent : « ting » aigu', {}),
        ('verre_toast_01', bsb('2887'), 'verre tapé avec un couvert (avant un discours) : « ting-ting-ting »', {}),
        ('verre_toast_02', bsb('2888'), 'verre tapé avec un couvert : « ting-ting »', {}),
        ('ding_instrument_01', 'oga:ui-sound-effects-button-clicks-user-feedback-notifications/ui_wav/ui_wav/Ding.wav', 'note de percussion réelle (bibliothèque VCSL/VSCO) : « ding » doux', {}),
        ('ding_instrument_grave_01', 'oga:ui-sound-effects-button-clicks-user-feedback-notifications/ui_wav/ui_wav/ding_deep.wav', 'note de percussion réelle plus grave : « dong »', {}),
        ('carillon_instrument_01', 'oga:ui-sound-effects-button-clicks-user-feedback-notifications/ui_wav/ui_wav/chimes.wav', 'carillon (vrais tubes) : petite cascade de notes', {}),
        ('clic_instrument_01', 'oga:ui-sound-effects-button-clicks-user-feedback-notifications/ui_wav/ui_wav/click_1.wav', 'petit clic de percussion réelle (bois)', {}),
        ('clic_instrument_02', 'oga:ui-sound-effects-button-clicks-user-feedback-notifications/ui_wav/ui_wav/click_3.wav', 'petit clic de percussion réelle', {}),
        ('pop_instrument_01', 'oga:ui-sound-effects-button-clicks-user-feedback-notifications/ui_wav/ui_wav/dum.wav', 'petit « doum » de percussion réelle : pop de message', {}),
        ('kalimba_deux_notes_01', 'oga:kalimba-two-notes/kalimba.wav', 'deux notes de kalimba : notification douce', {}),
        ('tambour_langue_acier_01', 'oga:mystery-sting/mystery_sting.ogg', 'quelques notes de tambour à langues d’acier qui résonnent : petit mystère', {}),
        ('cloche_verre_01', 'oga:glass-bell-sounds/hjm-glass_bell_1.wav', 'cloche de verre frappée doucement : « ting » limpide', {}),
        ('cloche_verre_02', 'oga:glass-bell-sounds/hjm-glass_bell_2.wav', 'cloche de verre frappée doucement', {}),
        ('cloche_verre_03', 'oga:glass-bell-sounds/hjm-glass_bell_4.wav', 'cloche de verre frappée doucement', {}),
        ('cloche_verre_04', 'oga:glass-bell-sounds/hjm-glass_bell_6.wav', 'cloche de verre frappée doucement', {}),
        ('notif_gazouillis_01', 'oga:modern-ringtone-chirptone/chirptone.wav', 'sonnerie faite à partir d’un vrai poussin qui piaille : « cui-cui » de notification', {})]:
    A(T + 'notifications/%s.wav' % nom, src, 'Notification / interface : %s. Peut servir de son de message façon Discord (sans être le vrai son de Discord).' % d,
      ['notification', 'ding', 'message', 'interface', 'discord_like'], int='faible', **kw)

# --- machines qui démarrent / s'éteignent
A(T + 'machines/demarrage_serveur_nas_01.wav', bsb('1622'), 'Démarrage d’un vrai serveur NAS (4 disques) : ventilateurs qui se lancent, disques qui démarrent un par un (25 s). Serveur Discord qui démarre / salle des serveurs.',
  ['demarrage', 'serveur', 'disque_dur', 'ventilateur', 'machine'], int='faible', seg=(0.0, 25.0), mode='amb')
A(T + 'machines/serveur_nas_en_marche_01.wav', bsb('1622'), 'Serveur NAS en marche : disques qui grattent et ventilation (20 s). Salle des serveurs, ordinateur qui travaille.',
  ['serveur', 'disque_dur', 'ventilateur', 'machine', 'boucle'], int='faible', seg=(60.0, 80.0), mode='amb')
A(T + 'machines/lecteur_cd_demarrage_01.wav', bsb('2651'), 'Lecteur CD qui démarre : mécanisme, moteur qui accélère, tête qui cherche (≈8 s).',
  ['demarrage', 'lecteur', 'mecanisme', 'machine'], int='faible', seg=(0.7, 8.5))
A(T + 'machines/lecteur_cd_demarrage_02.wav', bsb('2652'), 'Lecteur CD qui démarre, autre prise (≈8 s).', ['demarrage', 'lecteur', 'mecanisme', 'machine'], int='faible', seg=(1.0, 9.0))
A(T + 'machines/lecteur_cd_court_01.wav', bsb('2654'), 'Lecteur CD : petit démarrage bref (clac + moteur).', ['demarrage', 'lecteur', 'clic'], int='faible')
A(T + 'machines/disquette_insertion_01.wav', bsb('1395'), 'Disquette 3,5" qu’on insère dans un lecteur : clac mécanique.', ['disquette', 'insertion', 'retro', 'ordinateur'], int='moyenne')
A(T + 'machines/disquette_lecture_01.wav', bsb('1396'), 'Lecteur de disquette qui lit : grattements et cliquetis de tête (12 s). Chargement de données / virus.',
  ['disquette', 'lecture', 'donnees', 'chargement', 'ordinateur'], int='faible', seg=(0.0, 12.0), mode='amb')
A(T + 'machines/disquette_ejection_01.wav', bsb('1397'), 'Disquette éjectée : clac mécanique.', ['disquette', 'ejection', 'ordinateur'], int='moyenne')
A(T + 'machines/ventilateur_ordinateur_01.wav', bsb('0125'), 'Ventilation d’un ordinateur Power Mac G5 : souffle continu (10 s, à boucler). PC allumé dans la pièce.',
  ['ventilateur', 'ordinateur', 'continu', 'boucle', 'room_tone'], int='faible', seg=(0.0, 10.0), mode='amb')
A(T + 'machines/imprimante_laser_demarrage_01.wav', bsb('0394'), 'Imprimante laser qui démarre : moteurs, ventilation, mécanisme bruyant (12 s).',
  ['demarrage', 'imprimante', 'machine', 'moteur'], int='moyenne', seg=(0.0, 12.0), mode='amb')
A(T + 'machines/extinction_machine_01.wav', 'oga:machine-shutting-down/MachinePowerOff.ogg', 'Machine qui s’éteint : moteur qui ralentit et descend dans le grave (enregistrement d’aspirateur retravaillé). Ordinateur / robot qui s’éteint.',
  ['extinction', 'arret', 'machine', 'ordinateur', 'robot', 'power_down'], int='faible')
A(T + 'machines/extinction_ventilation_01.wav', bsb('0062'), 'Hotte aspirante à fond puis coupée : le souffle s’arrête et le moteur ralentit. Ordinateur / serveur qui s’éteint.',
  ['extinction', 'arret', 'ventilation', 'machine', 'power_down'], int='faible', seg=(9.0, 16.23))
for k, ev in enumerate([0, 2]):
    A(T + 'machines/disjoncteur_coupure_%02d.wav' % (k + 1), bsb('1092'), 'Disjoncteur électrique qui saute : « clac » sec. Coupure de courant.',
      ['disjoncteur', 'coupure_courant', 'clac', 'electricite'], int='moyenne', ev=(ev, 0.15))
for k, ev in enumerate([1, 3]):
    A(T + 'machines/disjoncteur_rearmement_%02d.wav' % (k + 1), bsb('1092'), 'Disjoncteur qu’on réarme : « clac » mécanique. Courant rétabli.',
      ['disjoncteur', 'retour_courant', 'clac', 'electricite'], int='moyenne', ev=(ev, 0.15))
for k, sid in enumerate(['3061', '3062', '3063']):
    A(T + 'machines/gros_interrupteur_industriel_%02d.wav' % (k + 1), bsb(sid),
      'Énorme interrupteur industriel « de film » qui claque avec résonance de grand hangar. Coupure générale / remise sous tension.',
      ['interrupteur', 'industriel', 'coupure_courant', 'remise_sous_tension', 'cinema'], int='forte',
      note='Montage par BigSoundBank à partir d’enregistrements (bruit d’interrupteur + barre de fer + réverbération).')
A(T + 'machines/moteur_carte_graphique_01.wav', 'oga:toy-car-motor-loop/toy_car_motor_engine_loop_sound.flac',
  'Ventilateur de carte graphique et disque dur enregistrés et mis en boucle : ronflement électrique serré (1,7 s). PC qui force, machine qui tourne.',
  ['machine', 'ventilateur', 'ordinateur', 'boucle'], int='moyenne', mode='amb')

# --- ajouts (2e passage) : réacteurs graves, débranchement, souris
A(T + 'propulseurs/reacteur_decollage_01.wav', 'oga:jet-engine-takeoff/engine_takeoff.wav',
  'Réacteur d’avion qui décolle (≈3,6 s) : rugissement qui enfle avec le « flanger » naturel du passage (effet Doppler). Gros propulseur qui part, fusée.',
  ['propulseur', 'reacteur', 'decollage', 'puissant', 'fusee', 'passage'], int='forte', mode='amb')
for k, f in enumerate(['engine1_0.wav', 'engine2.wav', 'engine3.wav']):
    A(T + 'propulseurs/reacteur_vaisseau_grave_%02d.wav' % (k + 1), 'oga:space-ship-engine-sounds/' + f,
      'Ronflement très grave de moteur de vaisseau (bourdonnement de four à micro-ondes enregistré, ralenti et grossi) : propulseur au ralenti, vaisseau / base de Metallix.',
      ['propulseur', 'reacteur', 'vaisseau', 'grave', 'continu', 'boucle'], int='moyenne', mode='amb')
A(T + 'propulseurs/grondement_grave_continu_01.wav', 'oga:underwater-or-space-engine-rumble/underwater_engine.mp3',
  'Grondement grave continu (mer agitée enregistrée, filtrée dans le grave) : moteur énorme au loin, salle des machines, sous-marin (20 s).',
  ['grondement', 'grave', 'moteur', 'continu', 'boucle', 'machine'], int='faible', seg=(10.0, 30.0), mode='amb')
A(T + 'propulseurs/grondement_grave_continu_02.wav', 'oga:underwater-or-space-engine-rumble/deep_rumble.ogg',
  'Grondement très grave (mer enregistrée, filtrée à 100 Hz) : sous-couche de tension, réacteur lointain (20 s).',
  ['grondement', 'grave', 'continu', 'boucle', 'tension'], int='faible', seg=(30.0, 50.0), mode='amb')
OW = 'oga:sound-effects-pack/x_Owlish Media Sound Effects/'
A(T + 'machines/debranchement_prise_01.wav', OW + 'Technology/plugpull.wav', 'Prise électrique qu’on arrache du mur : petit « clac » plastique. Ordinateur / robot débranché.',
  ['prise', 'debranchement', 'coupure_courant', 'clic', 'ordinateur'], int='faible')
for k, ev in enumerate([0, 2, 4]):
    A(T + 'machines/debranchement_prise_%02d.wav' % (k + 2), OW + 'Technology/plugpull2.wav', 'Prise qu’on débranche / rebranche : « clac » plastique sec.',
      ['prise', 'debranchement', 'branchement', 'clic'], int='faible', ev=(ev, 0.15))
A(T + 'clavier/souris_clics_molette_01.wav', OW + 'Technology/mouse-clicks-scrolls.wav', 'Vraie souris : clics et molette qui défile (≈16 s). Quelqu’un navigue sur l’ordinateur / sur Discord.',
  ['souris', 'clic', 'molette', 'ordinateur', 'navigation'], int='faible', mode='amb')

# ============================================== AMBIANCE ========================================================
M = 'ambiance/'
for nom, sid, s, d, ints in [
        ('murmure_foule_exterieur_01', '2968', (20, 50), 'une centaine de personnes qui discutent dehors (en français, inintelligible)', 'moyenne'),
        ('murmure_foule_exterieur_02', '3095', (30, 55), 'une centaine de personnes qui discutent dehors', 'moyenne'),
        ('murmure_foule_interieur_01', '3515', (10, 40), 'petite foule de 50-60 personnes qui discutent après un concert', 'moyenne'),
        ('murmure_foule_entracte_01', '0642', (20, 50), 'entracte dans un théâtre de Londres : brouhaha de salle', 'moyenne'),
        ('murmure_restaurant_01', '3542', (20, 45), 'petit restaurant d’une quinzaine de personnes, conversations en français', 'faible'),
        ('murmure_place_publique_01', '0526', (10, 35), 'une centaine de personnes en terrasse sur une place', 'moyenne')]:
    A(M + 'foule/%s.wav' % nom, bsb(sid), 'Vraie foule : %s. Fond de murmure à boucler.' % d,
      ['foule', 'murmure', 'brouhaha', 'boucle', 'serveur_plein'], int=ints, seg=s, mode='amb')
for nom, src, s, d, ints in [
        ('applaudissements_150_01', bsb('0019'), None, '150 personnes qui applaudissent (sans cris)', 'forte'),
        ('applaudissements_600_01', bsb('0021'), None, '600 personnes qui applaudissent (sans cris)', 'forte'),
        ('applaudissements_petit_groupe_01', bsb('0812'), None, '25-50 personnes qui applaudissent dehors', 'moyenne'),
        ('applaudissements_petit_groupe_02', bsb('0814'), None, '25-50 personnes qui applaudissent dehors', 'moyenne'),
        ('applaudissements_40_01', bsb('3517'), (0, 20), 'une quarantaine de personnes qui applaudissent', 'moyenne'),
        ('applaudissements_40_02', bsb('3520'), None, 'une quarantaine de personnes qui applaudissent', 'moyenne'),
        ('applaudissements_interieur_01', bsb('1765'), None, 'quelques personnes qui applaudissent dans une pièce', 'faible'),
        ('applaudissements_bar_01', bsb('2479'), None, 'public de bar qui applaudit et crie après un morceau', 'moyenne'),
        ('applaudissements_bar_02', bsb('2484'), None, 'public de bar qui applaudit et siffle', 'moyenne'),
        ('acclamations_ados_01', bsb('0236'), None, 'ados qui crient « ouais ! » et applaudissent', 'forte'),
        ('acclamations_ados_02', bsb('0237'), None, 'ados qui crient « ouais ! » et applaudissent', 'forte'),
        ('acclamations_foule_01', 'oga:free-crowd-cheering-sounds/gregor_quendel_-_free_crowd_cheering_sounds_-_mp3/Gregor Quendel - Free Crowd Cheering Sounds - MP3/Gregor Quendel - Crowd Cheering Sounds - 03 - Strong cheering - I.mp3', (0, 20), 'grosse foule qui acclame fort', 'forte'),
        ('acclamations_foule_02', 'oga:free-crowd-cheering-sounds/gregor_quendel_-_free_crowd_cheering_sounds_-_mp3/Gregor Quendel - Free Crowd Cheering Sounds - MP3/Gregor Quendel - Crowd Cheering Sounds - 05 - Soft cheering - I.mp3', (0, 20), 'foule qui acclame doucement', 'moyenne'),
        ('acclamations_foule_rythmees_01', 'oga:free-crowd-cheering-sounds/gregor_quendel_-_free_crowd_cheering_sounds_-_mp3/Gregor Quendel - Free Crowd Cheering Sounds - MP3/Gregor Quendel - Crowd Cheering Sounds - 08 - Rhythmic cheering.mp3', (0, 20), 'foule qui scande en rythme', 'forte'),
        ('acclamations_foule_03', 'oga:free-crowd-cheering-sounds/gregor_quendel_-_free_crowd_cheering_sounds_-_mp3/Gregor Quendel - Free Crowd Cheering Sounds - MP3/Gregor Quendel - Crowd Cheering Sounds - 07 - Soft cheering and chatter.mp3', (0, 20), 'foule qui acclame puis bavarde', 'moyenne'),
        ('applaudissements_grande_salle_01', 'oga:applause-in-a-large-hall-or-church/applause-clapping-church-crowd-immersive.wav', (0, 20), 'applaudissements d’une foule dans une grande église (on est au milieu)', 'forte'),
        ('applaudissements_hackathon_01', 'oga:well-done/Well Done CCBY3.flac', None, 'gens qui applaudissent à un hackathon : « bravo ! »', 'moyenne'),
        ('foule_cris_manifestation_01', bsb('0108'), None, 'manifestants qui crient des slogans en français (inintelligibles)', 'forte'),
        ('foule_cris_01', 'oga:crowd-shoutingspeaking-ambience/crowd_shouting_0.ogg', (0, 15), 'voix mélangées qui crient comme une foule en colère / une armée', 'forte')]:
    A(M + 'foule_reactions/%s.wav' % nom, src, 'Vrai enregistrement : %s.' % d,
      ['foule', 'reaction', 'applaudissements' if 'appl' in nom else 'acclamations', 'public'], int=ints, seg=s, mode='amb')
A(M + 'rires/rires_enfants_01.wav', bsb('1660'), 'Deux jeunes enfants qui rient aux éclats (vrai enregistrement).', ['rires', 'enfants', 'joie'], int='moyenne', mode='amb')
A(M + 'rires/gloussements_groupe_01.wav', 'oga:group-giggling/group_giggling.ogg', 'Gloussements de groupe (comédienne de doublage, prises superposées) : petits rires moqueurs.',
  ['rires', 'groupe', 'gloussements', 'moquerie'], int='moyenne', mode='amb')
for k, sid in enumerate(['1418', '1421']):
    A(M + 'rires/rire_enfant_chatouilles_%02d.wav' % (k + 1), bsb(sid), 'Petit garçon de 2-3 ans qui rit en se faisant chatouiller (vrai enregistrement).',
      ['rires', 'enfant', 'chatouilles'], int='moyenne', mode='amb')
for nom, src, s, d in [('piece_calme_appartement_01', bsb('0080'), (30, 60), 'appartement parisien, fenêtre fermée : bourdonnement grave lointain, ville étouffée'),
                       ('piece_calme_appartement_02', bsb('2387'), (20, 50), 'appartement en rez-de-chaussée, fenêtre fermée, jour de pluie : calme, quelques bruits lointains'),
                       ('bourdonnement_piece_01', 'oga:ambient-spaceship-hums/ambient_hum_0.mp3', (0, 30), 'ton de pièce enregistré (bourdonnement électrique de fond, façon vaisseau / salle des serveurs)'),
                       ('bourdonnement_piece_02', 'oga:ambient-spaceship-hums/ambient_hum2_0.mp3', (0, 30), 'ton de pièce enregistré, second bourdonnement'),
                       ('couloir_hopital_01', bsb('0874'), (20, 45), 'couloir de maternité : grand calme, pas et portes au loin')]:
    A(M + 'interieur/%s.wav' % nom, src, 'Ambiance intérieure (room tone) : %s.' % d, ['interieur', 'room_tone', 'calme', 'boucle'], int='faible', seg=s, mode='amb')
for nom, sid, s, d in [('soiree_amis_salon_01', '0681', (5, 35), 'soirée entre amis dans un salon : discussion animée en français, rires'),
                       ('ambiance_bar_01', '0480', (10, 35), 'petit café / bar : conversations, vaisselle'),
                       ('ambiance_bar_02', '0481', None, 'petit café / bar, autre prise'),
                       ('ambiance_cafe_01', '2561', (30, 55), 'terrasse intérieure d’un café à Brest : conversations, tasses'),
                       ('ambiance_restaurant_01', '3376', (20, 45), 'restaurant au brunch, environ 40 personnes')]:
    A(M + 'soiree/%s.wav' % nom, bsb(sid), 'Vraie ambiance : %s. Fond pour une soirée / un salon (en sourdine sous les dialogues).' % d,
      ['soiree', 'salon', 'conversations', 'boucle'], int='faible', seg=s, mode='amb',
      note='Contient des conversations en français : à garder bas sous les dialogues.')
for nom, src, s, d in [('nuit_grillons_campagne_01', bsb('1880'), (30, 60), 'nuit dans un pré : grillons des champs, quelques grenouilles'),
                       ('nuit_insectes_01', bsb('0110'), (5, 30), 'campagne la nuit : insectes, route lointaine, pas de vent'),
                       ('nuit_insectes_vent_01', bsb('1469'), (20, 45), 'campagne à 1 h du matin : insectes nocturnes, vent dans une haie'),
                       ('grillon_seul_01', bsb('1020'), None, 'un grillon des champs tout proche'),
                       ('grillons_01', 'oga:crickets/crickets_0.mp3', (0, 20), 'grillons enregistrés au Zoom H4N, seulement les insectes')]:
    A(M + 'nuit/%s.wav' % nom, src, 'Vraie ambiance de nuit : %s.' % d, ['nuit', 'grillons', 'insectes', 'calme', 'boucle'], int='faible', seg=s, mode='amb')
for nom, src, s, d in [('oiseaux_reveil_01', bsb('0222'), (30, 60), 'réveil des oiseaux un matin d’hiver à la campagne'),
                       ('oiseaux_reveil_02', bsb('0935'), (5, 30), 'campagne à 6 h 45 en avril : oiseaux'),
                       ('oiseaux_aube_01', bsb('1906'), (60, 90), 'campagne à l’aube au printemps : chœur d’oiseaux'),
                       ('matin_campagne_01', bsb('0912'), (20, 45), 'campagne le matin : oiseaux et un peu de vent'),
                       ('matin_dehors_01', 'oga:amb-morning-sounds-perfect-loop/amb_morning.wav', (0, 25), 'matin dehors (oiseaux, fond lointain)'),
                       ('parc_oiseaux_01', 'oga:park-ambiences/park_ambience_birds.wav', (0, 25), 'parc public près d’un bosquet : oiseaux qui pépient')]:
    A(M + 'matin/%s.wav' % nom, src, 'Vraie ambiance du matin : %s.' % d, ['matin', 'oiseaux', 'exterieur', 'boucle'], int='faible', seg=s, mode='amb')
for nom, src, s, d in [('vent_fort_arbres_01', bsb('0146'), (5, 30), 'vent fort dans un pin, aiguilles qui sifflent'),
                       ('vent_fort_village_01', bsb('0625'), (10, 35), 'vent fort dans un village, rafales'),
                       ('vent_sifflement_interieur_01', bsb('0147'), (10, 35), 'léger sifflement du vent entendu de l’intérieur par une fenêtre mal fermée'),
                       ('tempete_depuis_interieur_01', bsb('1714'), (10, 35), 'tempête (Ciara) entendue de l’intérieur d’une maison'),
                       ('vent_foret_01', bsb('0904'), (30, 55), 'vent dans les arbres d’une forêt'),
                       ('vent_parc_01', 'oga:park-ambiences/park_ambience_wind.wav', (0, 25), 'vent dans un parc')]:
    A(M + 'vent/%s.wav' % nom, src, 'Vrai vent : %s.' % d, ['vent', 'exterieur', 'boucle'], int='moyenne', seg=s, mode='amb')
for nom, sid, s, d, ints in [('battement_coeur_lent_01', '1929', (0, 20), 'cœur qui bat lentement (bruitage studio)', 'moyenne'),
                             ('battement_coeur_rapide_01', '1930', (0, 20), 'cœur qui bat vite, stress (bruitage studio)', 'moyenne'),
                             ('battement_coeur_02', '0218', None, 'dix battements de cœur', 'moyenne'),
                             ('battement_coeur_03', '0770', (0, 15), 'battements de cœur (technique de bruitage de cinéma)', 'moyenne'),
                             ('battement_coeur_unique_01', '0243', None, 'un seul battement, sec et percutant', 'forte'),
                             ('battement_coeur_unique_02', '0244', None, 'un seul battement de cœur', 'forte')]:
    A(M + 'coeur/%s.wav' % nom, bsb(sid), 'Battement de cœur : %s. Tension, suspense, ralenti.' % d, ['coeur', 'battement', 'tension', 'suspense'], int=ints, seg=s,
      mode='amb' if s else 'one')
for nom, src, d, ints, kw in [
        ('porte_ouverture_01', bsb('1702'), 'porte d’appartement parisien qui s’ouvre (grincement)', 'faible', {}),
        ('porte_ouverture_02', bsb('1703'), 'porte d’appartement qui s’ouvre', 'faible', {}),
        ('porte_ouverture_03', bsb('2418'), 'porte d’appartement qui s’ouvre', 'faible', {}),
        ('porte_ouverture_04', bsb('2419'), 'porte d’appartement qui s’ouvre', 'faible', {}),
        ('porte_fermeture_01', bsb('1704'), 'porte d’appartement qui se ferme', 'moyenne', {}),
        ('porte_fermeture_02', bsb('1705'), 'porte d’appartement qui se ferme', 'moyenne', {}),
        ('porte_fermeture_03', bsb('2421'), 'porte d’appartement qui se ferme', 'moyenne', {}),
        ('porte_fermeture_04', bsb('2422'), 'porte d’appartement qui se ferme', 'moyenne', {}),
        ('porte_claquement_01', bsb('0103'), 'porte qui claque', 'forte', {}),
        ('porte_claquement_02', bsb('0223'), 'porte qui claque', 'forte', {}),
        ('porte_claquement_03', bsb('1339'), 'porte intérieure qui claque avec un courant d’air', 'forte', {}),
        ('porte_claquement_04', bsb('1501'), 'porte intérieure qui claque avec un courant d’air', 'forte', {}),
        ('porte_grincement_ouverture_01', bsb('3205'), 'porte qui grince en s’ouvrant', 'moyenne', {}),
        ('porte_grincement_fermeture_01', bsb('3206'), 'porte qui grince en se fermant', 'moyenne', {}),
        ('porte_grincement_fermeture_02', bsb('3207'), 'porte qui grince en se fermant', 'moyenne', {}),
        ('porte_grincement_01', bsb('0302'), 'porte qui grince', 'moyenne', {}),
        ('porte_frapper_01', bsb('0015'), 'on frappe à une porte légère : toc (x5) puis toc-toc-toc', 'moyenne', {}),
        ('porte_verrou_01', bsb('0047'), 'verrou de salle de bain : on ferme, on ouvre, on ferme', 'faible', {}),
        ('porte_serrure_cle_01', bsb('0037'), 'clé qui ferme une porte intérieure légère', 'faible', {}),
        ('porte_interieure_fermeture_si_01', 'si:Interior-Door_Close.mp3', 'porte intérieure qui se ferme (Soundimage)', 'moyenne', {}),
        ('porte_verrou_si_01', 'si:Interior-Door_Lock.mp3', 'porte intérieure qu’on verrouille (Soundimage)', 'faible', {}),
        ('porte_deverrouillage_si_01', 'si:Interior-Door_Unlock.mp3', 'porte intérieure qu’on déverrouille (Soundimage)', 'faible', {})]:
    A(M + 'portes/%s.wav' % nom, src, 'Vraie porte : %s.' % d, ['porte', 'interieur', 'foley'], int=ints, **kw)
for nom, sid, s, d, ints in [('pas_homme_parquet_01', '0165', None, 'un homme qui marche sur un parquet (13 pas)', 'faible'),
                             ('pas_chaussures_parquet_01', '0376', (2, 14), 'pas en chaussures sur un vieux parquet', 'faible'),
                             ('pas_parquet_02', '1515', (3, 15), 'pas en chaussures sur un plancher, frottements de vêtements', 'faible'),
                             ('pas_chaussons_carrelage_01', '0179', None, 'pas en chaussons sur du carrelage', 'faible'),
                             ('pas_talons_01', '0166', None, 'pas en talons (9 pas)', 'moyenne'),
                             ('pas_talons_02', '2627', None, 'pas en talons', 'moyenne'),
                             ('pas_rapides_beton_01', '1318', (2, 12), 'pas rapides en chaussures sur du béton', 'moyenne'),
                             ('course_baskets_beton_01', '0514', None, 'quelqu’un qui court en baskets sur du béton', 'moyenne'),
                             ('pas_couloir_sol_plastique_01', '3440', (2, 14), 'pas qui crissent sur un sol plastique de couloir (école, bureau)', 'faible'),
                             ('couloir_metro_01', '0094', (0, 25), 'couloir du métro parisien : pas qui résonnent, escalator', 'faible')]:
    A(M + 'pas/%s.wav' % nom, bsb(sid), 'Vrais pas : %s.' % d, ['pas', 'couloir', 'marche', 'foley'], int=ints, seg=s, mode='amb' if s else 'one')
for nom, sid, s, d in [('ville_nuit_paris_01', '0680', (5, 35), 'Paris à 1 h du matin depuis un balcon : circulation lointaine, voix au loin'),
                       ('ville_nuit_apres_pluie_01', '0621', (5, 30), 'nuit après la pluie en hiver : rumeur de ville et route mouillée'),
                       ('ville_par_fenetre_01', '0081', (30, 60), 'appartement parisien fenêtre ouverte sur un boulevard'),
                       ('autoroute_lointaine_01', '0122', (10, 35), 'autoroute à 50 m : passages de voitures et camions'),
                       ('petite_rue_paris_01', '1713', (20, 45), 'petite rue parisienne le jour')]:
    A(M + 'ville/%s.wav' % nom, bsb(sid), 'Vraie ville : %s. Fond extérieur lointain.' % d, ['ville', 'exterieur', 'circulation', 'boucle'], int='faible', seg=s, mode='amb')

# --- papier (froissé, pages, feuilles)
KE = 'oga:50-rpg-sound-effects/x_RPGsounds_Kenney/OGG/'
for nom, src, d, kw in [
        ('papier_froisse_01', OW + 'Paper/crumples1.wav', 'feuille de papier qu’on froisse en boule (≈1,8 s)', {}),
        ('papier_froisse_02', OW + 'Paper/crumples2.wav', 'papier froissé, plus doux et plus long (≈2,2 s)', {}),
        ('page_tournee_01', OW + 'Paper/pageturn1.wav', 'page qu’on tourne vite : « frrt »', {}),
        ('page_tournee_02', OW + 'Paper/pageturn2.wav', 'page de livre qu’on tourne, avec froissement', {}),
        ('page_tournee_03', KE + 'bookFlip1.ogg', 'page qu’on tourne (claquement de papier)', {}),
        ('page_tournee_04', KE + 'bookFlip2.ogg', 'page qu’on tourne', {}),
        ('page_tournee_05', KE + 'bookFlip3.ogg', 'page qu’on tourne', {}),
        ('livre_ouvert_01', KE + 'bookOpen.ogg', 'livre qu’on ouvre', {}),
        ('livre_ferme_01', KE + 'bookClose.ogg', 'livre qu’on referme d’un coup : « clap »', {}),
        ('livre_pose_01', KE + 'bookPlace1.ogg', 'livre / liasse de papiers posé sur une table', {}),
        ('feuilles_qui_volent_01', OW + 'Paper/paper-sketchbook-page-flips-1.wav', 'pages de carnet qu’on fait défiler vite : feuilles qui claquent et volent (≈9 s)', dict(mode='amb')),
        ('feuilles_qui_volent_02', OW + 'Paper/paper-sketchbook-page-flips-2.wav', 'pages de carnet qui défilent et claquent (≈8 s)', dict(mode='amb'))]:
    A(M + 'papier/%s.wav' % nom, src, 'Vrai papier : %s.' % d, ['papier', 'foley', 'feuille'], int='faible', **kw)
# --- divers : horloge, nuit, tempête avec sirène
A(M + 'interieur/horloge_tic_tac_01.wav', OW + 'Ambience/loopable-ticking-clock.wav', 'Vraie horloge qui fait tic-tac (4 s, boucle). Attente, suspense, silence gênant.',
  ['horloge', 'tic_tac', 'attente', 'suspense', 'boucle'], int='faible', mode='amb')
A(M + 'nuit/nuit_grillons_campagne_02.wav', OW + 'Ambience/night-crickets-ambience-on-rural-property.wav', 'Vraie nuit à la campagne : grillons et insectes (30 s).',
  ['nuit', 'grillons', 'insectes', 'calme', 'boucle'], int='faible', seg=(20.0, 50.0), mode='amb')
A(M + 'vent/tempete_sirene_lointaine_01.wav', 'oga:storm-siren/storm_3_siren.ogg', 'Vrai enregistrement de tempête (inondations, Allemagne 2013) : pluie, vent et sirène d’alerte au loin (30 s). Ambiance d’alerte, ville menacée.',
  ['tempete', 'sirene', 'alerte', 'pluie', 'vent', 'exterieur'], int='moyenne', seg=(0.0, 30.0), mode='amb')

# ================================================ VOIX ==========================================================
V = 'voix/'
BR = 'oga:voice-clip-packs-for-visual-novels-and-rpgs/Free Voice Clips Pack - Bright Female_0/Free Voice Clips Pack - Bright Female/'
MA = 'oga:voice-clip-packs-for-visual-novels-and-rpgs/Free Voice Clips Pack - Mature Female/Free Voice Clips Pack - Mature Female/noises/'
CU = 'oga:24-cute-fighting-game-voice-recordings/cute/Female - '
for nom, src, d, kw in [
        ('sasaki_he_01', BR + '02-hey.wav', '« hé ! » clair et enjoué', {}),
        ('sasaki_he_02', BR + '01-hey.wav', '« hé ! » appel', {}),
        ('sasaki_he_03', BR + '03-hey.wav', '« hé… » plus posé', {}),
        ('sasaki_oh_01', BR + "02-oh is this the kinda thing you're into.wav", '« oh ! » (premier mot isolé d’une phrase enregistrée)', dict(seg=(0.15, 0.70))),
        ('sasaki_oh_02', BR + "01-oh is this the kinda thing you're into.wav", '« oh… » (premier mot isolé d’une phrase enregistrée)', dict(seg=(0.08, 0.64))),
        ('sasaki_oh_03', BR + "03-oh is this the kinda thing you're into.wav", '« oh ? » un peu plus long (premier mot isolé d’une phrase enregistrée)', dict(seg=(0.15, 0.84))),
        ('sasaki_hah_surprise_01', BR + '02-anime gasp.wav', '« hah ! » souffle de surprise façon anime (inspiration brusque)', {}),
        ('sasaki_hah_surprise_02', BR + '01-anime gasp.wav', 'souffle de surprise façon anime', {}),
        ('sasaki_hah_surprise_03', BR + '03-anime gasp.wav', 'souffle de surprise façon anime', {}),
        ('sasaki_rire_01', BR + '02-laughter.wav', 'petit rire « hihi »', {}),
        ('sasaki_rire_02', BR + '01-laughter.wav', 'petit rire', {}),
        ('sasaki_hein_01', MA + 'anime_eh.wav', '« hein ? » / « hm ? » interrogatif façon anime (même comédienne, autre registre)', {}),
        ('sasaki_haa_01', MA + 'anime_haa.wav', '« haa… » étonné / admiratif façon anime', {}),
        ('sasaki_wah_01', MA + 'anime_wah.wav', '« wah ! » étonné', {}),
        ('sasaki_ah_01', MA + 'anime_ah.wav', '« ah ! »', {}),
        ('sasaki_euh_01', MA + 'anime_uh.wav', '« euh… » hésitant', {}),
        ('sasaki_cartoon_aie_01', CU + 'Ow 1.wav', '« aïe ! » (voix aiguë à l’hélium, très dessin animé)', {}),
        ('sasaki_cartoon_ouf_01', CU + 'Oof 1.wav', '« ouf ! » bref (voix à l’hélium)', {}),
        ('sasaki_cartoon_hiya_01', CU + 'Hiya 1.wav', '« hiya ! » cri d’action (voix à l’hélium)', dict(ev=(0, 0.1))),
        ('sasaki_cartoon_aie_02', CU + 'Ouch 1.wav', '« aouch ! » (voix à l’hélium)', {})]:
    A(V + 'sasaki/%s.wav' % nom, src, 'Petite voix pour Sasaki (voix féminine claire et jeune, façon doublage de jeune garçon d’anime) : %s. À jouer au début d’une réplique.' % d,
      ['petite_voix', 'sasaki', 'enfant', 'onomatopee'], int='moyenne', perso='sasaki', ch='mono', maxlen=1.2, **kw)
for k, ev in enumerate([1, 3, 5, 6, 8, 11, 14, 16, 22, 24, 30, 31]):
    A(V + 'metallix/metallix_voix_%02d.wav' % (k + 1), 'oga:female-and-male-alienrobot-vocal-sfx/malealienrobotvocalsfxpack.wav',
      'Petite voix de Metallix : voix d’homme grave passée dans un effet robot (métallique, menaçante), sans mot reconnaissable. À jouer au début d’une réplique.',
      ['petite_voix', 'metallix', 'robot', 'vocoder', 'menacant'], int='moyenne', perso='metallix', ch='mono', maxlen=1.2, ev=(ev, 0.2))
for k, ev in enumerate([48, 49, 51, 52]):
    A(V + 'metallix/metallix_grave_%02d.wav' % (k + 1), 'oga:monster-battle-sounds/monster_battle_sounds.mp3',
      'Petite voix de Metallix, variante très grave : grognement vocal passé au vocoder « robot ». Colère, menace.',
      ['petite_voix', 'metallix', 'robot', 'vocoder', 'grave', 'colere'], int='forte', perso='metallix', ch='mono', maxlen=1.2, ev=(ev, 0.2))
for k, s in enumerate([(0.10, 0.80), (0.80, 1.40), (1.40, 2.06), (2.06, 2.80)]):
    A(V + 'metallix/metallix_douleur_%02d.wav' % (k + 1), 'oga:cyborg-hurt/cyborg_hurt.wav',
      'Metallix touché : cri de douleur de cyborg (voix bruitée et métallique, brève).',
      ['metallix', 'robot', 'douleur', 'touche', 'cyborg'], int='forte', perso='metallix', ch='mono', seg=s)
A(V + 'metallix/metallix_rire_01.wav', 'oga:evil-cyber-laugh/evil cyber laugh.wav',
  'Rire de hacker maléfique passé dans un effet « cyber » (voix d’homme grave, distordue, ≈2,3 s). Metallix qui jubile.',
  ['metallix', 'rire', 'mechant', 'hacker', 'robot'], int='forte', perso='metallix', ch='mono')
# --- cris de combat (optionnels)
YE = 'oga:male-gruntyelling-sounds/yelling sounds/yelling sounds/'
for k, f in enumerate(['1yell1', '1yell4', '1yell8', '2yell6', '3yell2', '3yell7', '3yell11', 'yell5', 'yell9', 'yell12']):
    A(V + 'combat_hommes/effort_homme_%02d.wav' % (k + 1), YE + f + '.wav', 'Cri d’effort / de frappe d’homme (enregistré au micro Neumann) : grognement ou cri bref.',
      ['combat', 'effort', 'cri', 'homme', 'frappe'], int='forte', perso='generique', ch='mono', optionnel=True, maxlen=1.6, fade_out=0.03)
AL = 'oga:voice-pack-universal-spurts/x/'
for k, n in enumerate([1, 3, 5, 8, 12, 16]):
    A(V + 'combat_hommes/cri_attaque_homme_%02d.wav' % (k + 1), AL + '(attack)_%02d.wav' % n, 'Cri d’attaque d’homme (comédien) : « ha ! », « hya ! » bref.',
      ['combat', 'attaque', 'cri', 'homme'], int='forte', perso='generique', ch='mono', optionnel=True)
for k, n in enumerate([1, 4, 7, 10, 13, 16]):
    A(V + 'combat_hommes/coup_recu_homme_%02d.wav' % (k + 1), AL + '(damage)_%02d.wav' % n, 'Homme qui prend un coup : « ugh ! », « argh » bref.',
      ['combat', 'douleur', 'touche', 'homme'], int='forte', perso='generique', ch='mono', optionnel=True)
for k, n in enumerate([1, 4, 8]):
    A(V + 'combat_hommes/grognement_homme_%02d.wav' % (k + 1), AL + '(grunt)_%02d.wav' % n, 'Grognement d’effort d’homme, court.',
      ['combat', 'effort', 'grognement', 'homme'], int='moyenne', perso='generique', ch='mono', optionnel=True)
BA = 'oga:11-male-human-paindeath-sounds/x/player/'
for k, f in enumerate(['pain1', 'pain2', 'pain3', 'pain4', 'pain5', 'pain6', 'painh', 'paino']):
    A(V + 'combat_hommes/douleur_homme_%02d.wav' % (k + 1), BA + f + '.wav', 'Cri de douleur d’homme (Michel Baradari) : homme touché.',
      ['combat', 'douleur', 'touche', 'homme'], int='forte', perso='generique', ch='mono', optionnel=True)
for k, f in enumerate(['die1', 'die2', 'deathh']):
    A(V + 'combat_hommes/ko_homme_%02d.wav' % (k + 1), BA + f + '.wav', 'Râle / cri d’homme mis K.-O. (Michel Baradari).',
      ['combat', 'ko', 'chute', 'homme'], int='forte', perso='generique', ch='mono', optionnel=True)
EP = 'oga:pain-sounds-by-emopreben/painsounds/Painsounds v2 - Track '
for k, f in enumerate(['1 - Arrrch', '2 - Hurgh', '3 - Huuurh', '4 - Arrggh ', '5 - Urggh', '6 - hyyrdhh']):
    A(V + 'combat_hommes/douleur_homme_%02d.wav' % (k + 9), EP + f + '.ogg', 'Grognement de douleur d’homme (EmoPreben).',
      ['combat', 'douleur', 'touche', 'homme'], int='forte', perso='generique', ch='mono', optionnel=True)
PS = 'oga:playersounds-1-by-emopreben/Playersounds - Wav/Playersounds - Wav/Playersounds - Track '
for k, f in enumerate(['5 - Hurt1', '6 - Hurt2', '7 - Hurt3', '8 - Hurt4']):
    A(V + 'combat_hommes/douleur_homme_%02d.wav' % (k + 15), PS + f + '.wav', 'Homme qui se fait mal : grognement bref (EmoPreben).',
      ['combat', 'douleur', 'touche', 'homme'], int='moyenne', perso='generique', ch='mono', optionnel=True)
for k, n in enumerate([2, 4, 6, 9, 11, 14]):
    A(V + 'combat_hommes/effort_tension_homme_%02d.wav' % (k + 1), 'oga:15-vocal-male-strainhurtpainjump-sounds/x/slightscream-%02d.flac' % n,
      'Homme qui force / se fait mal (cri étouffé, tension).', ['combat', 'effort', 'douleur', 'homme'], int='moyenne', perso='generique', ch='mono', optionnel=True)
for k, ev in enumerate([3, 4, 11]):
    A(V + 'combat_hommes/douleur_homme_%02d.wav' % (k + 19), 'oga:grunts-male-death-and-pain/death pain grunts.wav', 'Grognement de douleur d’homme (thebardofblasphemy).',
      ['combat', 'douleur', 'homme'], int='moyenne', perso='generique', ch='mono', optionnel=True, ev=(ev, 0.25))
for k, ev in enumerate([1, 2, 5]):
    A(V + 'combat_hommes/effort_heros_%02d.wav' % (k + 1), 'oga:generic-hero-effort-noises/Valiant Genericus (Effort Noises).wav', 'Cri d’effort de héros (« hah ! », « hyah ! »).',
      ['combat', 'effort', 'attaque', 'homme'], int='forte', perso='generique', ch='mono', optionnel=True, ev=(ev, 0.25))
A(V + 'combat_hommes/douleur_homme_22.wav', bsb('2361'), 'Cri de douleur d’homme : « argh ! » (BigSoundBank).', ['combat', 'douleur', 'homme'], int='forte', perso='generique', ch='mono', optionnel=True)
for k, ev in enumerate([0, 1, 3, 4, 5, 6]):
    A(V + 'combat_femmes/douleur_femme_%02d.wav' % (k + 1), 'oga:female-hurt-grunts-groans/female_hurt_grunts_groans_1.ogg',
      'Femme touchée : grognement / gémissement de douleur (comédienne de doublage).', ['combat', 'douleur', 'touche', 'femme'], int='moyenne',
      perso='generique', ch='mono', optionnel=True, ev=(ev, 0.25))
for k, ev in enumerate([0, 1, 2, 3, 4]):
    A(V + 'combat_femmes/effort_femme_%02d.wav' % (k + 1), 'oga:female-warrior-grunts/Grunts HD Deep.mp3', 'Cri d’effort de guerrière (grognement de frappe).',
      ['combat', 'effort', 'frappe', 'femme'], int='forte', perso='generique', ch='mono', optionnel=True, ev=(ev, 0.25))
for k, ev in enumerate([0, 1, 2]):
    A(V + 'combat_femmes/cri_guerriere_%02d.wav' % (k + 1), 'oga:female-warrior-cheer/weirdwarriornosieslol.mp3', 'Cri de guerre / de victoire de femme.',
      ['combat', 'cri', 'victoire', 'femme'], int='forte', perso='generique', ch='mono', optionnel=True, ev=(ev, 0.25))
for nom, src, d, ints, kw in [
        ('surprise_homme_01', AL + '(surprised)_01.wav', 'homme surpris : « oh ! »', 'moyenne', {}),
        ('surprise_homme_02', AL + '(surprised)_04.wav', 'homme surpris', 'moyenne', {}),
        ('surprise_homme_03', AL + '(surprised)_08.wav', 'homme surpris', 'moyenne', {}),
        ('halete_homme_01', AL + '(gasp)_01.wav', 'homme qui retient son souffle (hoquet de surprise)', 'faible', {}),
        ('hmm_homme_01', AL + 'Hmm_01.wav', '« hmm… » qui réfléchit', 'faible', {}),
        ('hein_homme_01', AL + 'Huh_01.wav', '« hein ? »', 'faible', {}),
        ('woah_homme_01', AL + 'Woah_01.wav', '« woah ! »', 'moyenne', {}),
        ('ouf_homme_01', AL + 'Phew_01.wav', '« pfiou » soulagé', 'faible', {}),
        ('rire_homme_01', AL + '(laugh)_01.wav', 'petit rire d’homme', 'moyenne', {}),
        ('ooooh_femme_01', 'oga:oooooooooooooo/oooooooooo.ogg', 'long « ooooh » de femme (étonnement, moquerie)', 'moyenne', {}),
        ('soupir_femme_01', MA + 'sigh1.wav', 'soupir de femme', 'faible', {}),
        ('grognement_agace_femme_01', MA + 'annoyed_grumble.wav', 'grognement agacé de femme (« mmh ! »)', 'faible', {}),
        ('petit_rire_femme_01', MA + 'small_single_laugh.wav', 'petit rire bref de femme', 'faible', {}),
        ('rire_femme_01', MA + 'laugh.wav', 'rire de femme', 'moyenne', {}),
        ('essoufflement_homme_01', bsb('1103'), 'homme essoufflé après un effort (10 s)', 'faible', dict(seg=(0, 10), mode='amb')),
        ('essoufflement_femme_01', bsb('1345'), 'femme essoufflée (10 s)', 'faible', dict(seg=(5, 15), mode='amb')),
        ('soupir_homme_01', bsb('1404'), 'homme qui soupire par le nez', 'faible', {}),
        ('soupir_homme_02', bsb('1405'), 'homme qui soupire par la bouche', 'faible', {}),
        ('baillement_homme_01', bsb('1406'), 'homme qui bâille', 'faible', {})]:
    A(V + 'generique/%s.wav' % nom, src, 'Réaction vocale : %s.' % d, ['voix', 'reaction', 'generique'], int=ints, perso='generique', ch='mono', optionnel=True, **kw)


# Sélection conseillée pour la scène d'essai (petites voix courtes de début de réplique)
RECO = {'voix/metallix/' + n + '.wav' for n in ['metallix_grave_01', 'metallix_grave_02', 'metallix_grave_03', 'metallix_grave_04',
                                                 'metallix_voix_01', 'metallix_voix_08', 'metallix_voix_11', 'metallix_voix_12']} | \
       {'voix/sasaki/' + n + '.wav' for n in ['sasaki_he_01', 'sasaki_he_02', 'sasaki_he_03', 'sasaki_oh_01', 'sasaki_oh_02',
                                               'sasaki_hein_01', 'sasaki_ah_01', 'sasaki_wah_01']}
for _it in ITEMS:
    if _it['out'] in RECO:
        _it['tags'] = _it['tags'] + ['selection_conseillee']

# ----------------------------------------------------------------------------------------------------------------
def credits(recs, titre):
    from collections import OrderedDict
    by = OrderedDict()
    for r in recs:
        k = (r['pack'], r['auteur'], r['licence'], r['source'])
        by.setdefault(k, []).append(os.path.basename(r['fichier']))
    L = ['CRÉDITS DES BRUITAGES — assets/sfx/%s/' % titre, '=' * 72,
         'Uniquement de vrais enregistrements téléchargés (aucun son synthétisé par nous).',
         'Traitement appliqué : découpe, suppression du silence, fondu 5 ms / 10 ms, 48 kHz 16 bits, crête -1 dBFS.',
         '%d fichiers, %d sources.' % (len(recs), len(by)), '',
         'À METTRE DANS LE GÉNÉRIQUE (licences avec attribution obligatoire) :']
    seen = set()
    for (pack, aut, lic, url), fs in by.items():
        if lic.startswith('CC0'):
            continue
        key = (pack, aut)
        if key in seen:
            continue
        seen.add(key)
        L.append('  - %s par %s — %s — %s' % (pack.replace('OpenGameArt : ', ''), aut, lic.split(' (')[0] if lic.startswith('CC') else lic, url))
    L += ['  Les sources CC0 (BigSoundBank / Joseph Sardin, etc.) ne demandent rien, mais on les remercie aussi.', '',
          'DÉTAIL PAR SOURCE', '-' * 72]
    for (pack, aut, lic, url), fs in sorted(by.items()):
        L += ['Pack    : ' + pack, 'Auteur  : ' + aut, 'Licence : ' + lic, 'URL     : ' + url,
              'Fichiers (%d) : %s' % (len(fs), ', '.join(fs)), '']
    L += ['Licences : CC0 1.0 = https://creativecommons.org/publicdomain/zero/1.0/',
          '           CC-BY 3.0 = https://creativecommons.org/licenses/by/3.0/ ; CC-BY 4.0 = https://creativecommons.org/licenses/by/4.0/',
          '           Soundimage = https://soundimage.org/ (attribution : « Sound effects: Eric Matyas, www.soundimage.org »)']
    return '\n'.join(L) + '\n'


def main():
    cats = sys.argv[1:] or ['tech', 'ambiance', 'voix']
    for cat in cats:
        items = [it for it in ITEMS if it['out'].startswith(cat + '/')]
        recs = []
        for it in items:
            try:
                recs.append(process(it))
                r = recs[-1]
                print('%-62s %6.2fs %dch rms%6.1f %s' % (r['fichier'], r['duree_s'], r['canaux'], r['_controle']['rms_db'],
                                                         'ECRETAGE_SOURCE=%d' % r['_controle']['paliers_ecretage_source'] if r['_controle']['paliers_ecretage_source'] else ''))
            except Exception as e:
                print('ERREUR', it['out'], e)
        outs = {r['fichier'] for r in recs}
        assert len(outs) == len(recs), 'noms en double'
        base = os.path.join(SFX, cat)
        json.dump(recs, open(os.path.join(base, 'catalog.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        subs = sorted({os.path.dirname(r['fichier']) for r in recs})
        for s in subs:
            sub = [r for r in recs if os.path.dirname(r['fichier']) == s]
            json.dump(sub, open(os.path.join(SFX, s, 'catalog.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        open(os.path.join(base, 'CREDITS.txt'), 'w', encoding='utf-8').write(credits(recs, cat))
        # fichiers .wav orphelins (présents mais plus dans la liste)
        for dp, _, fs in os.walk(base):
            for f in fs:
                if f.endswith('.wav') and os.path.relpath(os.path.join(dp, f), SFX) not in outs:
                    print('ORPHELIN (supprimé) :', os.path.relpath(os.path.join(dp, f), SFX))
                    os.remove(os.path.join(dp, f))
        print(cat, len(recs), 'fichiers')


if __name__ == '__main__':
    main()
