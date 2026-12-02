"""SCÈNE 4 « Expulsés » (4:15 -> 5:25 dans la structure ; fiche story/structure.md §4 sc. 4) — #général qui s'assombrit.

  python3 -I scenes/s04_expulses.py            construit, mixe, rend out/film/s04.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s04_expulses.py build      construction + timeline + crédits seulement (+ mesures de rythme)
  python3 -I scenes/s04_expulses.py png [f …]  images de contrôle + planche-contact

Déroulé : ils rient devant la télé (suite directe de la sc. 3) -> Ink, de dos : « Y a des gens qui partent. » ->
notifications d'expulsion en haut à droite, le compteur de membres chute (1 024 -> 612 -> 87 -> 8) ; derrière la bande
qui regarde la télé, les PNJ partent en pixels ; Max est PROJETÉ contre la fenêtre et la traverse en pixels (recette
« lourd » de analysis/ref_combat.md §2.3 appliquée au décor : anticipation qui grésille, vol rapide qui décélère avec images
fantômes, caméra qui suit, arrêt sur image vivant, secousse ±48 px ×0,7/image) ; Evan fonce à la fenêtre en 5 images
(traînées, lignes de vitesse) : « HÉ ! REVENEZ ! » ; Luna : « Ils se font tous virer ! » ; Ashura : « …C'est un raid. »
(répliques courtes et nerveuses sur la cascade : les huit parlent dans la scène)... et son sprint du retour s'éteint : il vacille, son aura bleue clignote (« Wesh… j'me sens
lourd. ») ; les logs d'audit (Luna) ; tout le monde se tourne vers Sasaki ; les réflexes, tous bloqués à l'écran (/ban,
paramètres, anti-raid — Erzo, voix off : « Il t'a dit NON, là ?! ») ; Ink se retourne à moitié et explique (la tour, vue par la fenêtre) ; la télé devient rouge ;
« ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !!! » ; « Metallix est en train d'écrire… » -> « Bienvenue. » ; clac : noir.

Géographie (#général, vue 'general' : mur du fond, 2 fenêtres sur la cour à gauche, la télé derrière la caméra) : la bande
debout face à la télé dans l'ordre de la sc. 5 (Evan, Ink, Erzo, Darky, Sasaki, Ashura, Luna, Hanane, de gauche à droite) ;
Ink commence à ses logs, de dos, devant la fenêtre de droite (x -300) ; les PNJ au fond (d 112-136). Vue 'tele' (contrechamp)
pour l'ouverture (la bande assise de dos, comme la fin de la sc. 3) et pour la télé qui devient rouge (comme le début de la sc. 5).

Musique : le jingle du best-of à la télé (« Deliciously Sour », Matthew Pablo, CC-BY 3.0) se déforme (bande qui ralentit)
puis se coupe sur la projection de Max ; « Security Breach » (Eric Matyas, Soundimage) sous la cascade et les réflexes,
jusqu'à la télé rouge ; puis seulement les notifications, le cœur, le silence.
"""
import os, sys, math, json, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop  # noqa: F401  À IMPORTER EN PREMIER : sinon decor_ecole s'enregistre par-dessus les décors intérieurs
from engine import kit, ui, decor_interieurs as di, paths
from engine import s04_expulses  # noqa: F401  (fx s04_pnj ; ui s04_compteur, s04_notif, s04_discord, s04_ecrit)
from engine.director import FPS
from engine.gfx import W, H

# demande de l'utilisateur : « rapide pour les combats, PAS rapide pour les dialogues, rallonge un peu »
kit.TEMPO_DIALOGUE = 1.3
kit.PAUSE_DIALOGUE = 15

NOM = 's04'
N_IMAGES = 2817
WORK = os.path.join(ROOT, 'work', 's04')
MUSIQUE_SRC = 'assets/music/libres/03_tension_intrusion/security_breach.mp3'
MUSIQUE = 'work/s04/security_breach_boucle.wav'
BOUCLE = (30.418, 51.177)    # points de boucle calés sur les temps (librosa) : 51,18 s -> 30,42 s
JINGLE_SRC = 'assets/music/libres/02_soiree_potes/deliciously_sour.mp3'
JINGLE = 'work/s04/jingle_deforme.wav'
JINGLE_T0 = 53.0          # la suite exacte du jingle de la sc. 3 (qui s'arrête à 53 s du fichier)

HEROS = ('evan', 'ink', 'erzo', 'darky', 'sasaki', 'ashura', 'luna', 'hanane')
X = {'evan': -165.0, 'ink': -112.0, 'erzo': -60.0, 'darky': 52.0, 'sasaki': 104.0, 'ashura': 156.0, 'luna': 206.0, 'hanane': 254.0}
POSE_TV = {'evan': 'neutre_de_face', 'ink': 'face_camera', 'erzo': 'de_face_determine', 'darky': 'neutre_face_camera',
           'sasaki': 'de_face_neutre', 'ashura': 'face_camera', 'luna': 'bras_croises_face_neutre', 'hanane': 'de_face_poings_sur_hanches'}
INK_LOGS = (-300.0, 10.0)                  # Ink à ses logs, de dos, devant la fenêtre de droite
EVAN_FEN = -352.0                          # Evan devant la fenêtre
EVAN_ARRET = -246.0                        # où son sprint du retour s'éteint
# ouverture : la bande assise de dos devant la télé (vue 'tele'), exactement comme la fin de la sc. 3
TELE_X = dict(luna=-66.0, darky=-40.0, sasaki=-14.0, erzo=12.0, hanane=38.0, evan=64.0)
TELE_DOS = dict(luna='de_dos', darky='de_dos', sasaki='de_dos_debout', erzo='de_dos', hanane='de_dos', evan='de_dos')
# PNJ en papier au fond (x, d, hauteur, couleur, pseudo, forme, regard, féminin)
PNJ = [(-430.0, 118.0, 31.0, '#9ab0d8', 'Kévin', 0, 1, False), (-372.0, 126.0, 29.0, '#e8a0b0', 'Inès', 2, -1, True),
       (-330.0, 136.0, 30.0, '#f0d27a', 'Max', 1, 1, False), (-150.0, 128.0, 29.0, '#f4b6c2', 'Nina', 2, 1, True),
       (124.0, 112.0, 30.0, '#a8d8a0', 'Yanis', 1, 1, False), (176.0, 122.0, 28.0, '#f0c890', 'Lola', 2, -1, True),
       (262.0, 126.0, 30.0, '#d8c49a', 'Sami', 1, -1, False), (372.0, 116.0, 31.0, '#c0a8e0', 'Tom', 0, -1, False)]
PNJ_COL = {p[4]: p[3] for p in PNJ}
FLOT = [('Mehdi', 0), ('Clara', 1), ('Lucas', 0), ('Sofia', 1), ('Rayan', 0), ('Emma', 1), ('Noah', 0), ('Léa', 1), ('Adam', 0),
        ('Chloé', 1), ('Ilyes', 0), ('Manon', 1), ('Hugo', 0), ('Jade', 1), ('Enzo', 0), ('Lina', 1), ('Nathan', 0), ('Zoé', 1)]
COLS = ['#9ab0d8', '#e8a0b0', '#a8d8a0', '#f0c890', '#c0a8e0', '#f4b6c2', '#9fd3e6', '#d8c49a']
RIM_LUNE = dict(color='#a9c6ff', amt=0.55, light=(-1.0, 0.75), width=1, halo=0.16, keep_outline=True)
GRADE_SOIR = dict(kit.GRADE_BG, mul=(0.84, 0.81, 0.84), con=1.38, sat=1.12)


def jingle_deforme(dur_s, def_s):
    """extrait du jingle (la télé) de dur_s secondes dont les def_s dernières se déforment comme une bande qui cale (vrai
    enregistrement transformé, rien de synthétisé) : pleurage qui grandit puis vitesse 1 -> 0,25"""
    out = os.path.join(ROOT, JINGLE)
    JINGLE_DUR, JINGLE_DEF = float(dur_s), float(def_s)
    import librosa, soundfile as sf
    os.makedirs(WORK, exist_ok=True)
    y, sr = librosa.load(os.path.join(ROOT, JINGLE_SRC), sr=48000, mono=False, offset=JINGLE_T0, duration=JINGLE_DUR + 2.0)
    y = np.atleast_2d(y)
    n_out = int(JINGLE_DUR * sr)
    t = np.arange(n_out) / sr
    t_def = JINGLE_DUR - JINGLE_DEF
    u = np.clip((t - t_def) / JINGLE_DEF, 0, 1)
    rate = 1.0 - 0.75 * u ** 2.2 + 0.07 * np.sqrt(u) * np.sin(2 * np.pi * 5.5 * t)
    pos = np.concatenate([[0.0], np.cumsum(rate[:-1])])
    yo = np.stack([np.interp(pos, np.arange(y.shape[1]), ch) for ch in y], 1)
    env = np.clip((JINGLE_DUR - t) / 0.03, 0, 1)[:, None] * (1.0 - 0.3 * u[:, None])
    sf.write(out, (yo * env).astype(np.float32), sr, subtype='FLOAT')
    print(f'  [s04] jingle déformé : {JINGLE_DUR:.2f} s dont {JINGLE_DEF:.2f} s déformées -> {JINGLE}')
    return out


def musique_boucle(dur_s=110.0):
    """« Security Breach » (60,8 s) est plus court que la scène rallongée : le vrai enregistrement est bouclé sur deux temps
    forts (51,18 s -> 30,42 s, raccords de 60 ms à puissance constante), rien de synthétisé"""
    out = os.path.join(ROOT, MUSIQUE)
    cache = os.path.join(ROOT, 'work', 'kit', 'musique', 'security_breach_boucle_48k.wav')
    if os.path.exists(out) and os.path.exists(cache): return out
    import librosa, soundfile as sf
    os.makedirs(WORK, exist_ok=True)
    y, sr = librosa.load(os.path.join(ROOT, MUSIQUE_SRC), sr=48000, mono=False)
    y = np.atleast_2d(y).T.astype(np.float32)
    a, b = (int(round(t * sr)) for t in BOUCLE)
    xf = int(0.06 * sr)
    u = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    fo, fi = np.cos(u * np.pi / 2), np.sin(u * np.pi / 2)
    res = y[:b + xf].copy()
    while len(res) < dur_s * sr:
        seg = y[a:]
        res[-xf:] = res[-xf:] * fo + seg[:xf] * fi
        res = np.concatenate([res, seg[xf:b - a + xf]]) if len(res) + len(y) - a < dur_s * sr else np.concatenate([res, seg[xf:]])
    sf.write(out, res, sr, subtype='FLOAT')
    if os.path.exists(cache): os.remove(cache)
    print(f'  [s04] musique bouclée : {len(res) / sr:.1f} s -> {MUSIQUE}')
    return out


def cartes_tele():
    """la carte de la télé à la fin de la sc. 3 (copiée depuis work/s03 si elle existe) ; sinon le titre BEST-OF"""
    src = os.path.join(ROOT, 'work', 's03', 'tele_evan.png')
    dst = os.path.join(WORK, 'tele_evan.png')
    if not os.path.exists(dst) and os.path.exists(src):
        os.makedirs(WORK, exist_ok=True); shutil.copy(src, dst)
    return dst if os.path.exists(dst) else 'bestof'


def build():
    carte = cartes_tele()
    musique_boucle()
    D, S = kit.scene(images=N_IMAGES, vue=di.bg('general', 'soir'), lumiere='crepuscule')
    D.bg['grade'] = dict(GRADE_SOIR)
    A = {k: kit.acteur(D, k, X[k], face=1, pose=POSE_TV[k]) for k in HEROS}
    E, I, K, DK, SK, AS, LU, HA = (A[k] for k in HEROS)
    EA = kit.acteur(D, 'evan_alt', X['evan'], face=1, pose='rire'); EA.visible = False
    st = dict(vue='general', tv=carte, tv_lueur=0.45, noir=0.0, noir_cible=0.0, flicks=[], part={}, notifs=[], pnj=True,
              aura=None, nflot=0)
    kit.musique(D, MUSIQUE, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.4, cles=[(0, -80.0)])

    def mus_cle(f, db):
        """automatisation de la musique (kit.musique copie la liste : on écrit dans la sienne)"""
        D.kit['musique']['cles'].append((int(f), float(db)))
    snd = lambda nom, vol=1.0, **kw: kit.sfx(D, nom, vol, **kw)

    # ------------------------------------------------------------------ lumière : la salle qui s'assombrit (mix vers 'noir')
    def lumiere():
        while True:
            st['noir'] += (st['noir_cible'] - st['noir']) * 0.06
            fl = sum(a for (f0, n, a) in st['flicks'] if f0 <= D.f < f0 + n)
            b = dict(D.bg); b['mix'] = (di.variante(st['vue'], 'noir'), float(min(1.0, st['noir'] + fl)))
            b['dim'] = float(min(0.5, st.get('dim', 0.32) * st['noir'] + 0.6 * fl)); D.bg = b
            yield 1
    D.go(lumiere(), 'fx')

    def flick(n=3, amt=0.3, son=True):
        st['flicks'].append((D.f, n, amt))
        if son: snd('tech/glitch/ampoule_clignote_0%d' % (1 + len(st['flicks']) % 4), 0.45)

    # ------------------------------------------------------------------ décor, acteurs, effets à remettre après chaque coupe
    def place_tv():
        for k, a in A.items():
            a.x, a.y, a.d, a.face, a.visible = X[k], 0.0, 0.0, 1, True
            a.pose(POSE_TV[k])
        I.x, I.d = INK_LOGS; I.pose('de_dos')
        EA.visible = False

    def vue(nom):
        if st['vue'] == nom: return
        g = D.bg.get('grade')
        kit.decor(D, di.bg(nom, 'soir')); D.bg['grade'] = g
        st['vue'] = nom
        b = dict(D.bg); b['mix'] = (di.variante(nom, 'noir'), float(st['noir'])); D.bg = b

    def pnj_fx():
        for (x, d, h, col, nom, forme, face, fem) in PNJ:
            fp = st['part'].get(nom)
            if fp is not None and D.f >= fp + 30: continue
            p = dict(x=x, d=d, h=h, col=col, nom=nom, forme=forme, face=face, f0=D.f)
            if nom == 'Max' and 'ej' in st: p['ej'] = st['ej']
            elif fp is not None: p['part'] = fp
            st.setdefault('pnj_fx', {})[nom] = D.fx('s04_pnj', 900, 'under', **p)

    def habille():
        """effets du décor à remettre après chaque coupe (les coupes du kit arrêtent les effets du plan précédent)"""
        if st['vue'] == 'general':
            z_plan = D.kit['tl']['coupes'][-1]['z'] if D.kit['tl']['coupes'] else 5.0
            if st['pnj'] and z_plan <= 8.01: pnj_fx()      # PNJ seulement dans les plans larges (comme la sc. 3)
            if st['tv'] and st['tv_lueur'] > 0: di.ecran(D, 900, st['tv'], vue='general', lueur=st['tv_lueur'])
        else:
            if st.get('canape'): di.premier_plan(D, 900, 'tele', 'soir', objets=[('canape_dos', 0.0, -14.0)])
            st['tv_fx'] = di.ecran(D, 900, st['tv'] or 'eteint', vue='tele', lueur=1.0)
        if st['aura']: aura_clignote(*st['aura'])

    def coupe(fn, *args, **kw):
        r = fn(D, *args, **kw)
        habille()
        return r

    def gp(a, **kw):
        if st.get('dial') and kw.get('duree'): kw['duree'] = int(kw['duree'] * 1.5)   # plans de dialogue rallongés : la poussée aussi
        kit._annule_triche(D)
        d0 = a.d
        a.d = 0.0
        r = coupe(kit.gros_plan, a, **kw)
        if d0: D.kit['triche'][a] = (a.x, d0)
        return r

    def large(cx, z, pieds=0.86, duree=60, pousse=1.02, label=None):
        return coupe(kit.plan_large, cx, z=z, pieds=pieds, duree=duree, pousse=pousse, label=label)

    def insert(label, n, **p):
        kit._coupe(D, 'insert', label, D.cam.cx, D.cam.cy, D.cam.z, 30.0, n, False, 1.0)
        e = D.ui('s04_discord', n, **p)
        for u in [u for u in D.uis if u['kind'] == 'subtitle']:     # une réplique commencée avant l'insert reste PAR-DESSUS
            D.uis.remove(u); D.uis.append(u)
        return e

    def alt(on, pose='rire'):
        if on:
            EA.x, EA.y, EA.d, EA.face = E.x, E.y, E.d, E.face
            EA.visible = True; E.visible = False; EA.pose(pose)
        else:
            EA.visible = False; E.visible = True

    # ------------------------------------------------------------------ compteur, notifications, départs
    compteur = {'e': None, 'vals': []}

    def membres(v, son=True):
        if compteur['e'] is None:
            compteur['vals'] = [(D.f, v)]
            compteur['e'] = D.ui('s04_compteur', None, vals=list(compteur['vals']), f0=D.f, size=46)
            return
        compteur['vals'] = compteur['vals'] + [(D.f, v)]
        compteur['e']['p']['vals'] = compteur['vals']

    def notif(nom, fem=False, col=None, dur=56, vol=0.6, son=True):
        for e in st['notifs']:
            if e['t0'] + e['dur'] > D.f:
                sl = e['p']['slot'] + 1
                e['p']['slot'] = sl; e['p']['moves'] = e['p']['moves'] + [(D.f, sl)]
        e = D.ui('s04_notif', dur, nom=nom, texte='a été expulsée' if fem else 'a été expulsé', col=col or PNJ_COL.get(nom, COLS[len(st['notifs']) % 8]),
                 f0=D.f, moves=[(D.f, 0)], slot=0)
        st['notifs'].append(e)
        if son:
            snd(['tech/notifications/pop_instrument_01', 'tech/notifications/clic_instrument_01',
                 'tech/notifications/ding_instrument_01'][len(st['notifs']) % 3], vol)

    def flot(n=1, vol=0.45):
        for _ in range(n):
            nom, fem = FLOT[st['nflot'] % len(FLOT)]; st['nflot'] += 1
            notif(nom, fem, col=COLS[st['nflot'] % 8], dur=40, vol=vol)

    def part(nom, son=True):
        """le PNJ part en pixels (expulsé) à cette image"""
        st['part'][nom] = D.f
        e = st.get('pnj_fx', {}).get(nom)
        if e is not None and e['t0'] + e['dur'] > D.f: e['p']['part'] = D.f
        if son:
            snd('puissance/teleportation/disparition_pop_0%d' % (1 + len(st['part']) % 6), 0.55)
            snd('tech/glitch/interference_hf_0%d' % (1 + len(st['part']) % 6), 0.22, dur=0.35, fo=0.1)

    def aura_clignote(f0, f1, motif=(5, 3, 3, 4, 6, 2, 2, 5, 1, 6, 2, 8)):
        """aura bleue d'Evan qui clignote (segments allumés / éteints, de plus en plus faible) entre f0 et f1 (absolus)"""
        for e in st.setdefault('aura_fx', []):          # les segments à venir posés avant la coupe (sinon : doublés)
            if e['t0'] > D.f: e['dur'] = 0
        st['aura_fx'] = []
        f, on, i = f0, True, 0
        while f < f1:
            n = motif[i % len(motif)]
            if on and f + n > D.f:
                a0 = max(f, D.f)
                pw = max(0.25, 1.0 - (f - f0) / max(1.0, f1 - f0) * 0.7)
                st['aura_fx'].append(D.fx('aura', f + n - a0, 'under', attach=E, delay=a0 - D.f, scheme='blue',
                                          h=E.sh.stand_h * 1.5, w=E.sh.stand_w * 0.85, power=pw, fadein=1, fadeout=1))
                st['aura_fx'].append(D.fx('aura', f + n - a0, 'over', attach=E, delay=a0 - D.f, scheme='blue',
                                          h=E.sh.stand_h * 1.2, w=E.sh.stand_w * 0.7, power=pw * 0.12, fadein=1, fadeout=1))
            f += n; on = not on; i += 1

    def tour_vers(a, cible, pose):
        a.face = 1 if cible.x > a.x else -1
        a.pose(pose)

    # ================================================================== la scène
    def main():
        snd('ambiance/soiree/soiree_amis_salon_01', 0.14, dur=9.0, fi=0.2, fo=2.5)
        ev_j = D.sfx(JINGLE, 0.42, pan=0.0)
        ev_j['tag'] = 'tele'

        # 1. vue 'tele' : ils rient devant le best-of (suite directe de la sc. 3)
        st['canape'] = True
        vue('tele')
        for k, a in A.items():
            if k in TELE_X:
                a.x, a.y, a.d, a.visible = TELE_X[k], 13.0, 0.0, True
                a.pose(TELE_DOS[k])
            else:
                a.visible = False
        AS.visible = True; AS.x, AS.y, AS.d = 104.0, 0.0, 6.0; AS.pose('dos_tourne')
        kit._coupe(D, 'large', 'ils rient devant la télé', -2.0, 44.0, 4.4, 30.0, 40, True, 1.03)
        habille()
        snd('ambiance/rires/gloussements_groupe_01', 0.6, dur=1.6, fo=0.6)
        snd('voix/generique/rire_homme_01', 0.35, dur=1.0, fo=0.3)
        yield 12
        part('Kévin', son=False)
        membres('1 024')
        notif('Kévin')
        yield 4
        membres('1 023')
        yield 20

        # 2. GP Ink, de dos devant ses logs
        st['canape'] = False
        vue('general'); place_tv()
        gp(I, duree=80, pousse=1.05, taille=0.82, tete=0.14)
        r = kit.replique(D, 'ink', 'Evan. Y a des gens qui partent.')
        yield 28
        part('Inès', son=False)
        notif('Inès', fem=True)
        membres('1 019')
        yield r - 28

        # 3. GP Evan : il riait encore
        E.face = -1
        alt(True, 'rire')
        gp(E, duree=40, pousse=1.02)
        yield 8
        alt(False); E.pose('choque')
        yield kit.replique(D, 'evan', '…Hein ?', dur=40)

        # 4. plan large : la bande regarde la télé, derrière eux la salle se vide (le jingle commence à se déformer)
        st['f_def'] = D.f
        E.face = 1; E.pose(POSE_TV['evan'])
        large(-20.0, 3.4, pieds=0.88, duree=46, label='la salle se vide derrière eux')
        st['noir_cible'] = 0.08
        kit.replique(D, 'ink', 'Beaucoup.', acteur=I, dur=39)
        yield 6
        part('Nina'); notif('Nina', fem=True); membres('1 007'); flick(2, 0.2)
        yield 12
        part('Yanis'); notif('Yanis'); membres('988')
        yield 10
        flot(1); membres('961')
        yield 14

        # 5. Max PROJETÉ contre la fenêtre (coup lourd sur le décor : anticipation, vol, arrêt vivant, traversée en pixels)
        large(-330.0, 5.0, pieds=0.93, duree=60, pousse=1.04, label='Max projeté par la fenêtre')
        fe = D.f + 8
        st['ej'] = dict(f=fe, n=6, hold=6, x1=-432.0, y1=104.0, tilt=28.0, arc=8.0, vdir=(-7.0, -2.6))
        st['pnj_fx']['Max']['p']['ej'] = st['ej']
        snd('tech/glitch/champ_electromagnetique_02', 0.5, dur=0.5, fo=0.1, f=fe - 5)
        yield 6
        D.cam.to(8, 'io', z=5.0 * 1.12, cx=-372.0, cy=D.cam.cy + 6)              # la caméra pousse... et suit
        yield 2
        snd('combat/whoosh/whoosh_lourd_03', 0.9)
        D.fx('lines_d', 7, 'screen', ang=160, n=22, speed=380, len=520, alpha=0.3, fadein=1, fadeout=3)
        yield 6
        # contre la vitre : l'image ne meurt jamais pendant l'arrêt (glitch, secousse qui décroît, éclats)
        f_hit = D.f; st['f_hit'] = f_hit
        kit.impact(D, 'metallix', 'Max (PNJ)', 3, 'projeté contre la fenêtre, la traverse en pixels (lourd, sur le décor)')
        snd('combat/chutes/impact_mur_02', 1.0, coup=3)
        snd('combat/coups/coup_poing_lourd_04', 0.7, coup=3)
        snd('tech/glitch/interference_gsm_01', 0.55, dur=0.5, fo=0.15)
        snd('puissance/verre/glace_craque_01', 0.6)
        mus_cle(f_hit - 1, -80.0); mus_cle(f_hit, -1.0)
        for e_ in D.audio:                               # la télé : le jingle déformé se coupe net sur l'impact
            if e_.get('tag') == 'tele':
                e_['dur'] = max(0.05, (f_hit - e_['f']) / FPS); e_['fo'] = 0.02
        D.cam.shake(48, 9)
        D.glitch(3, amt=0.8)
        D.fx('jag', 2, 'over', x=-432.0, y=114.0, r=300, n=13, rin=0.35, color=(255, 255, 255), alpha=0.85, d=136)
        D.fx('hit', 4, 'over', x=-432.0, y=114.0, r=34, scheme='red', ang=165, streaks=8, d=136)
        D.fx('sparks', 16, 'over', x=-432.0, y=114.0, n=16, speed=6, scheme='cyan', ang=165, spread=90, d=136)
        D.flash(2, color=(90, 60, 255), alpha=0.25)
        flick(4, 0.35)
        membres('612')
        notif('Max', vol=0.8)
        yield 6
        snd('puissance/teleportation/disparition_pop_03', 0.8)
        st['part']['Max'] = f_hit + 6
        yield 8
        E.pose('sursaut')
        yield 8

        # 6. Evan fonce à la fenêtre (rapidité : 187 unités en 5 images, traînées, lignes de vitesse)
        large(-300.0, 4.4, pieds=0.90, duree=34, pousse=1.0, label='Evan fonce à la fenêtre')
        st['noir_cible'] = 0.14
        yield 3
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.55; E.trail_step = 1
        snd('combat/whoosh/dash_ultra_rapide_02', 0.9, at=E)
        D.fx('lines_d', 8, 'screen', ang=180, n=24, speed=420, len=640, alpha=0.32, fadein=1, fadeout=3)
        D.cam.to(7, 'out', cx=-340.0)
        yield from S.dash(E, EVAN_FEN, dur=5, anim='sprint', snd=False)
        E.pose('neutre_profil'); E.trail_n = 0
        D.fx('puff', 12, x=E.x - 6, y=0, kind='skid', flip=True, vx=-1.4)
        D.fx('puff', 10, x=E.x + 4, y=0, kind='dust_s', vx=-0.8)
        snd('combat/chutes/glissade_legere_01', 0.6, at=E)
        D.go(D.move(E, dx=-9.0, dur=5, e='out'))
        yield 7
        E.pose('de_dos')
        kit.replique(D, 'evan', 'HÉ ! REVENEZ !', pos='haut', dur=40, x=W * 0.40, maxw=1000)     # (la voix continue sur l'insert du fond)
        flot(1); membres('574')
        yield 9

        # 7. la cascade : notifications en rafale, le compteur s'effondre
        st['pnj'] = True
        for k in ('ashura', 'luna', 'hanane'): A[k].visible = False          # (insert au fond : ils sont hors champ)
        kit._annule_triche(D)
        coupe(kit._coupe, 'insert', 'au fond : Lola et Sami partent en pixels', 222.0, 62.0, 8.0, 40.0, 24, True, 1.03)
        D.bg['dof'] = 0.4
        yield 3
        part('Lola'); notif('Lola', fem=True, vol=0.5); membres('503')
        yield 6
        part('Sami'); notif('Sami', vol=0.5); membres('441')
        yield 6
        flot(1); membres('356')
        yield 9
        D.bg.pop('dof', None)
        for k in ('ashura', 'luna', 'hanane'): A[k].visible = True
        LU.face = -1; LU.pose('surprise_de_face')
        gp(LU, duree=20, pousse=1.04, label='Luna, les notifications')
        kit.replique(D, 'luna', 'Ils se font tous virer !', pose='surprise_de_face', dur=48)   # (continue sur la liste)
        flot(1); membres('270'); flick(2, 0.2)
        yield 7
        flot(1); membres('187')
        yield 7
        part('Tom', son=False)
        flot(1)
        yield 6
        insert('la liste des membres se vide', 30, mode='membres', n0=187, n1=87, t_vide=24, zoom=1.0, pousse=0.002,
               foc=(1000, 600))
        snd('tech/glitch/interference_gsm_03', 0.3, dur=1.0, fo=0.2)
        for i in range(6):
            snd('tech/notifications/clic_instrument_02', 0.35, f=D.f + 2 + i * 4)
        yield 26
        membres('87')
        yield 4
        AS.face = -1; AS.pose('regard_baisse')
        gp(AS, duree=34, pousse=1.03, label='Ashura : c\'est un raid')
        kit.replique(D, 'ashura', "…C'est un raid.", pose='regard_baisse', dur=44)
        flot(2, 0.4); membres('61')
        st['noir_cible'] = 0.2
        yield 18
        flot(1, 0.4); membres('40'); flick(2, 0.25)
        yield 18
        flot(1, 0.35)
        yield 12

        # 8. Evan veut repartir : le sprint s'éteint, il vacille, son aura clignote
        E.face = 1; E.pose('neutre_profil')
        large(-300.0, 4.6, pieds=0.90, duree=40, pousse=1.02, label='le sprint d\'Evan s\'éteint')
        f_a = D.f
        st['aura'] = (f_a, f_a + 130)
        aura_clignote(f_a, f_a + 130)
        snd('puissance/charge/aura_02', 0.5, dur=0.8, fo=0.3)
        yield 4
        E.trail_n = 2; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.35; E.trail_step = 2
        E.play('sprint', fps=22, loop='loop')
        snd('combat/whoosh/whoosh_tres_court_02', 0.6, at=E)
        D.go(D.move(E, x=EVAN_ARRET, dur=12, e='out3'))
        flot(1, 0.4); membres('23')
        yield 6
        snd('puissance/charge/descente_puissance_02', 0.8)
        E.play('court', fps=12, loop='loop')
        yield 6
        E.trail_n = 0
        E.pose('vacille_panique')                      # (image fixe) : il vacille sur un pied, on le fait tanguer
        D.go(D.move(E, dx=5.0, dur=3, e='out'))
        membres('12'); flick(3, 0.3)
        snd('puissance/electricite/ampoule_gresille_01', 0.5, at=E)
        yield 3
        D.go(D.move(E, dx=-7.0, dur=4, e='io'))
        yield 5
        membres('8')
        snd('tech/notifications/ding_instrument_grave_01', 0.7)
        yield 10

        # 9. GP Evan : « Wesh… j'me sens lourd. »
        E.pose('gene_sueur'); E.face = 1
        st['dial'] = True
        gp(E, duree=60, pousse=1.04)
        yield kit.replique(D, 'evan', "Wesh… j'me sens lourd.", pose='gene_sueur')
        st['aura'] = None
        for e in st['aura_fx']:
            if e['t0'] + e['dur'] > D.f: e['dur'] = max(0, D.f - e['t0'])

        # 10. les logs d'audit (Luna)
        insert("journal d'audit", 98, mode='audit', t_stop=24, key_y=470, zoom=1.0, pousse=0.0012, foc=(1100, 470))
        snd('tech/clavier/souris_molette_clic_01', 0.5)
        yield 6
        yield kit.replique(D, 'luna', 'Metallix… ajouté par… Sasaki.', dur=75)
        # 11. GP Luna : Administrateur.
        LU.face = -1; LU.pose('surprise_de_face')
        gp(LU, duree=44, pousse=1.03)
        yield kit.replique(D, 'luna', 'Administrateur.', pose='surprise_de_face', dur=52)

        # 12. tout le monde se tourne vers Sasaki
        for k in HEROS: A[k].visible = True
        I.x, I.d = INK_LOGS; I.pose('de_dos'); E.x = EVAN_ARRET
        K.face = 1; K.pose('neutre_3_4_calme'); DK.face = 1; DK.pose('neutre')
        AS.face = -1; AS.pose('neutre'); LU.face = -1; LU.pose('explique_main_tendue'); HA.face = -1; HA.pose('regard_en_coin')
        SK.face = 1; SK.pose('neutre_profil')
        coupe(kit.plan_groupe, K, DK, SK, AS, LU, HA, marge=0.07, duree=64, label='tout le monde se tourne vers Sasaki')
        yield 8
        snd('combat/whoosh/whoosh_vetement_02', 0.6)
        for (a, pose) in ((K, 'serieux_3_4'), (DK, 'de_profil'), (AS, 'bras_croises'), (LU, 'bras_croises_regard_noir'),
                          (HA, 'regard_en_coin')):
            tour_vers(a, SK, pose)
            yield 2
        SK.pose('gene_mains_jointes')
        snd('ambiance/coeur/battement_coeur_unique_01', 0.9)
        yield 32
        # 13. GP Sasaki (muet)
        SK.face = -1; SK.pose('honteux_tete_basse')
        gp(SK, duree=30, pousse=1.04, taille=0.85, tete=0.14)
        snd('ambiance/coeur/battement_coeur_unique_02', 0.8)
        yield 20
        snd('ambiance/coeur/battement_coeur_unique_01', 0.7)
        yield 18
        # 14. GP Darky, très bas
        DK.face = 1; DK.pose('de_profil')
        gp(DK, taille=1.3, tete=0.06, duree=40, pousse=1.02)
        yield kit.replique(D, 'darky', '…Sasaki.', vol=0.6, dur=52)

        # 15. les réflexes : /ban Metallix -> ERREUR
        insert('/ban Metallix', 66, mode='ban', t_type=3, t_send=20, t_err=25, zoom=1.0, pousse=0.0015, foc=(1180, 760),
               secousses=[(25, 34)])
        snd('tech/clavier/clavier_rapide_02', 0.6, dur=0.55, fi=0.02, fo=0.08, f=D.f + 3)
        snd('tech/clavier/bouton_interface_05', 0.6, f=D.f + 20)
        snd('tech/bips/acces_refuse_buzzer_03', 0.9, f=D.f + 25)
        snd('tech/bips/erreur_buzz_jeu_01', 0.45, f=D.f + 25)
        yield 64
        # 16. Evan : C'EST MON SERVEUR !
        E.face = 1; alt(True, 'crie_en_gesticulant')
        gp(EA, duree=48, pousse=1.0)
        D.cam.shake(16, 6)
        yield kit.replique(D, 'evan', "C'EST MON SERVEUR !", acteur=EA, pos='cri', pose='crie_en_gesticulant')
        # 17. Hanane
        HA.face = -1; HA.pose('regard_en_coin')
        gp(HA, duree=70, pousse=1.03)
        yield kit.replique(D, 'hanane', 'Techniquement, il était à moi avant.', pose='regard_en_coin')
        # 18. Evan : PAS MAINTENANT HANANE !
        alt(True, 'quoi_de_face')
        gp(EA, duree=50, pousse=1.0, tete=0.10)
        D.cam.shake(22, 7)
        yield kit.replique(D, 'evan', 'PAS MAINTENANT HANANE !', acteur=EA, pos='cri', geste='proteste_de_face', fps=12,
                           apres='crie_en_gesticulant')
        alt(False); E.face = 1; E.pose('agace')
        # 19. Luna retire ses droits à Sasaki -> PARAMÈTRES : VERROUILLÉS
        LU.face = -1; LU.pose('pointe_du_doigt')
        gp(LU, duree=46, pousse=1.03)
        yield kit.replique(D, 'luna', 'Je retire ses droits !', pose='pointe_du_doigt', dur=57)
        insert('paramètres verrouillés', 56, mode='params', t_click=12, t_lock=17, zoom=1.0, pousse=0.0015, foc=(1180, 640),
               secousses=[(17, 30)])
        snd('tech/clavier/souris_clic_01', 0.8, f=D.f + 12)
        snd('ambiance/portes/porte_verrou_01', 0.9, f=D.f + 17)
        snd('tech/bips/acces_refuse_buzzer_01', 0.8, f=D.f + 17)
        flick(2, 0.2, son=False)
        yield 54
        # 20. Ink : anti-raid -> Metallix : non. / Invitations : désactivées
        I.pose('de_dos')
        gp(I, duree=36, pousse=1.04, taille=0.82, tete=0.14)
        yield kit.replique(D, 'ink', 'Anti-raid.', dur=44)
        insert('anti-raid : Metallix : non.', 84, mode='antiraid', t_click=9, t_non=14, t_inv=25, zoom=1.0, pousse=0.0015,
               foc=(1100, 560), secousses=[(14, 16), (25, 22)])
        snd('tech/clavier/souris_clic_02', 0.8, f=D.f + 9)
        snd('tech/clavier/interrupteur_micro_01', 0.7, f=D.f + 10)
        snd('tech/notifications/ding_instrument_grave_01', 0.8, f=D.f + 14)
        snd('ambiance/portes/porte_claquement_02', 0.8, f=D.f + 25)
        r = kit.replique(D, 'erzo', "Il t'a dit NON, là ?!", delay=15, dur=52)        # (voix off sur l'insert : la vanne nerveuse)
        st['noir_cible'] = 0.26
        yield r

        # 21. Ink se retourne à moitié
        I.pose('de_dos')
        gp(I, duree=74, pousse=1.03, taille=0.95, tete=0.13, label='Ink se retourne à moitié')
        yield 2
        I.play(['r1_12', 'r1_11', 'r1_10'], fps=12, loop='once')
        snd('combat/whoosh/whoosh_tissu_01', 0.4, at=I)
        yield kit.replique(D, 'ink', "C'est pas un membre.")
        I.raw('r1_10')
        LU.face = -1; LU.pose('surprise_de_face')
        gp(LU, duree=46, pousse=1.03)
        yield kit.replique(D, 'ink', "C'est une appli.", acteur=I)
        # 22. contrechamp : Sasaki qui écoute (il comprend : la main à la bouche, puis la honte)
        SK.face = -1; SK.pose('hesite_main_a_la_bouche')
        gp(SK, duree=76, pousse=1.03)
        r = kit.replique(D, 'ink', "Elle tient par l'autorisation de Sasaki.", acteur=I)
        yield 52
        SK.pose('honteux_tete_basse')
        yield r - 52
        # 23. Sasaki : Je la retire ! ... Je peux pas !
        SK.pose('motive_poing_leve')
        gp(SK, duree=40, pousse=1.02, tete=0.14)
        yield kit.replique(D, 'sasaki', 'Je la retire !', pose='motive_poing_leve', dur=49)
        gp(SK, duree=86, pousse=1.04, taille=0.9, tete=0.16)       # large : il trébuche, l'anim descend
        D.cam.shake(10, 5)
        snd('tech/bips/acces_refuse_buzzer_04', 0.6)
        yield kit.replique(D, 'sasaki', "…Je peux pas ! Il m'a déconnecté de mon compte !", geste='trebuche_mains_a_la_tete',
                           fps=12, apres='choque')
        # 24. plan à deux Ink / Evan : la seule sortie
        E.x = EVAN_ARRET; E.face = -1; E.pose('gene_sueur'); E.visible = True; EA.visible = False
        I.raw('r1_10'); I.face = 1
        coupe(kit.plan_a_deux, E, I, remplir=0.66, duree=90)
        yield kit.replique(D, 'ink', "Alors y a qu'un endroit.", acteur=I)
        # 25. Ink montre la fenêtre (dehors, la tour) : il pivote, bras tendu vers la fenêtre de gauche
        I.raw('r1_10'); I.face = 1
        large(-383.0, 6.0, pieds=0.86, duree=110, pousse=1.04, label='Ink montre la fenêtre : la tour')
        snd('ambiance/vent/vent_sifflement_interieur_01', 0.3, dur=2.2, fi=0.3, fo=0.6)
        yield 3
        snd('combat/whoosh/whoosh_tissu_01', 0.45, at=I)
        yield kit.replique(D, 'ink', 'Les paramètres, en haut de la tour.', acteur=I, geste=['r5_1', 'r5_2', 'r5_3'], fps=10,
                           apres=None)
        I.raw('r1_10')
        # 26. GP Sasaki : l'espoir
        SK.face = -1; SK.pose('gene_mains_jointes')
        gp(SK, duree=78, pousse=1.03)
        r = kit.replique(D, 'ink', 'Celui qui a autorisé peut toujours retirer.', acteur=I)
        yield 47
        SK.pose('idee_index_leve')
        yield r - 47
        # 27. GP Ink : À la main.
        I.raw('r1_10')
        gp(I, duree=40, pousse=1.02)
        yield kit.replique(D, 'ink', 'À la main.', dur=47)
        # 28. plan à deux : sauf supprimer le serveur
        E.face = -1; E.pose('neutre_profil')
        coupe(kit.plan_a_deux, E, I, remplir=0.72, duree=80, pousse=1.04)
        yield kit.replique(D, 'ink', 'Il peut tout faire.', acteur=I)
        gp(I, duree=50, pousse=1.03)
        yield kit.replique(D, 'ink', 'Sauf supprimer le serveur.')
        # 29. GP Evan : c'est lui, le proprio
        E.face = 1; E.pose('regarde_en_bas')
        gp(E, duree=56, pousse=1.05)
        yield kit.replique(D, 'ink', "Ça, c'est que le proprio.", acteur=I)

        # 30. la télé devient rouge (vue 'tele' : la bande de dos, comme le début de la sc. 5)
        vue('tele')
        st['tv'] = 'neige'
        for a in A.values(): a.visible = False
        E.visible = True; E.x, E.y, E.d, E.face = -64.0, 0.0, -95.0, 1; E.pose('de_dos')
        K.visible = True; K.x, K.y, K.d, K.face = 58.0, 0.0, -95.0, 1; K.pose('de_dos')
        kit._coupe(D, 'large', 'la télé devient rouge', -4.0, 46.0, 4.2, 40.0, 40, True, 1.06)
        habille()
        mus_cle(D.f - 14, -1.0); mus_cle(D.f + 4, -80.0)
        snd('tech/glitch/interference_gsm_02', 0.55, dur=1.2, fo=0.3)
        snd('puissance/electricite/bourdonnement_ht_01', 0.5, dur=3.2, fi=0.1, fo=0.6)
        snd('puissance/grondements/grondement_fond_01', 0.55, dur=4.0, fi=0.4, fo=0.8)
        D.glitch(2, 0.6)
        yield 8
        st['tv'] = 'rouge'
        D.stop_fx(st['tv_fx'])
        st['tv_fx'] = di.ecran(D, 900, 'rouge', vue='tele', lueur=1.4)
        D.glitch(2, 0.9)
        st['noir_cible'] = 0.36
        flick(3, 0.25, son=False)
        yield 30

        # 31. GP Darky : ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !!!
        vue('general'); place_tv()
        st['tv_lueur'] = 0.9
        st['pnj'] = False
        DK.face = 1; DK.pose('poings_au_ciel_dents_serrees')
        gp(DK, duree=80, pousse=1.0, taille=1.2)
        D.cam.shake(26, 8)
        yield kit.replique(D, 'darky', 'ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !!!', geste='crie_poings_leves', fps=8,
                           apres='fulmine_poings_leves')
        DK.pose('crie_de_rage')

        # 32. la bande dans la lueur rouge : « Metallix est en train d'écrire… » -> « Bienvenue. » -> clac, noir
        place_tv()
        I.x, I.d, I.face = X['ink'], 0.0, 1; I.pose(POSE_TV['ink'])
        coupe(kit.plan_groupe, E, I, K, DK, SK, AS, LU, HA, marge=0.05, pieds=0.62, duree=60, pousse=1.03,
              label="Metallix est en train d'écrire")
        ecrit = D.ui('s04_ecrit', N_IMAGES, msg=60)
        snd('ambiance/coeur/battement_coeur_lent_01', 0.7, dur=1.6, fo=0.4)
        for i, dt in enumerate((0, 12, 21, 29, 35, 40, 44, 48)):          # les notifications de plus en plus vite... puis rien
            snd('tech/notifications/clic_instrument_0%d' % (1 + i % 2), 0.3, f=D.f + dt)
        yield 8
        SK.pose('recule_effraye')
        yield 6
        LU.pose('surprise_de_face'); HA.pose('regard_en_coin'); HA.face = -1
        yield 46
        # « Bienvenue. » : insert plein écran, le message claque
        kit._coupe(D, 'insert', '« Bienvenue. »', D.cam.cx, D.cam.cy, D.cam.z, 30.0, 32, False, 1.0)
        snd('tech/notifications/ding_instrument_grave_01', 1.0)
        snd('tech/glitch/champ_electromagnetique_03', 0.5, dur=0.6, fo=0.2)
        D.glitch(2, 0.7)
        yield 32
        # clac : les lumières s'éteignent (coupe sur le clac : la bande dans le noir, la lune et la lueur rouge de la télé,
        # le même éclairage que le début de la sc. 5)
        ecrit['dur'] = D.f - ecrit['t0']
        st['noir'] = 1.0; st['noir_cible'] = 1.0; st['dim'] = 0.16
        D.bg['grade'] = dict(kit.GRADE_BG)
        for a in A.values(): S.rim(a, **RIM_LUNE)
        st['tv_lueur'] = 1.3
        E.pose('choque'); E.face = 1; DK.pose(POSE_TV['darky'])
        coupe(kit.plan_groupe, E, I, K, DK, SK, AS, LU, HA, marge=0.05, duree=40, pousse=1.04, label='clac : noir')
        snd('tech/machines/disjoncteur_coupure_01', 1.0)
        snd('tech/machines/extinction_machine_01', 0.6)
        D.cam.shake(6, 4)
        print(f'  [s04] dernier plan à l image {D.f} (N = {D.N}, reste {D.N - D.f})')
        yield max(1, D.N - D.f)

    D.run(main())
    jingle_deforme(st['f_hit'] / FPS, (st['f_hit'] - st['f_def']) / FPS)
    return D


def mesures(D):
    """contacts/s, coupes/min, durée moyenne des plans, trous entre répliques"""
    tl = D.kit['tl']
    dur = D.N / FPS
    cs = sorted({c['image'] for c in tl['coupes']})
    rep = sorted(tl['repliques'], key=lambda r: r['image'])
    trous = [(b['image'] - (a['fin_image'])) / FPS for a, b in zip(rep, rep[1:])]
    for a, b in zip(rep, rep[1:]):
        if b['image'] - a['fin_image'] > 9:
            print(f"    trou {(b['image'] - a['fin_image']) / FPS:.2f} s : {a['texte'][:30]!r} ({a['fin_image']}) -> {b['texte'][:30]!r} ({b['image']})")
    plans = [(b - a) / FPS for a, b in zip(cs, cs[1:] + [D.N])]
    m = dict(duree_s=round(dur, 2), coupes=len(cs), coupes_par_min=round(len(cs) / dur * 60, 1),
             plan_moyen_s=round(dur / max(1, len(cs)), 2), plan_max_s=round(max(plans), 2), contacts=len(tl['impacts']),
             contacts_par_s=round(len(tl['impacts']) / dur, 3), repliques=len(rep),
             trou_max_s=round(max(trous), 2) if trous else 0, trous_sup_0_3=[round(t, 2) for t in trous if t > 0.3],
             fin_derniere_replique=round(rep[-1]['fin_image'] / FPS, 2) if rep else 0)
    print('  MESURES', json.dumps(m, ensure_ascii=False))
    return m


def _build_et_mesure():
    D = build()
    mesures(D)
    return D


def credit_musique():
    """la musique est jouée depuis la boucle de travail (work/s04) : remet le crédit complet du catalogue (Soundimage)"""
    p = os.path.join(ROOT, 'out', 'film', NOM + '_credits.txt')
    if not os.path.exists(p): return
    L = open(p, encoding='utf-8').read().split('\n')
    c = kit._credit_musique(MUSIQUE_SRC)
    if not c or 'MUSIQUE' not in L: return
    i = L.index('MUSIQUE'); j = i + 1
    while j < len(L) and L[j].strip(): j += 1
    blk = ['MUSIQUE', f"  « {c['titre']} » — {c['auteur']} ({c.get('site', '')})", f"    Licence : {c['licence']} — {c.get('licence_url', '')}",
           f"    Page : {c.get('url', '')}", f"    Crédit : {c.get('credit', '')}",
           '    ATTENTION : licence Soundimage = crédit obligatoire DANS la vidéo (carton de fin).',
           f'    Fichier : {MUSIQUE_SRC} — le vrai enregistrement bouclé sur deux temps forts ({BOUCLE[1]:.2f} s -> {BOUCLE[0]:.2f} s,',
           f'    raccords de 60 ms ; rien de synthétisé : {MUSIQUE}) ; entre sur la projection de Max, coupée net sur la télé rouge',
           '    (extrait, volume automatisé, baissé sous les petites voix, passe-haut 35 Hz).']
    open(p, 'w', encoding='utf-8').write('\n'.join(L[:i] + blk + L[j:]))


def credit_jingle():
    p = os.path.join(ROOT, 'out', 'film', NOM + '_credits.txt')
    if not os.path.exists(p): return
    txt = open(p, encoding='utf-8').read()
    if 'Deliciously Sour' in txt: return
    add = ['', 'MUSIQUE À LA TÉLÉ (jingle du best-of)',
           '  « Deliciously Sour » — Matthew Pablo (www.matthewpablo.com), OpenGameArt.org',
           '    Licence : CC-BY 3.0 — https://creativecommons.org/licenses/by/3.0/',
           '    Page : https://opengameart.org/content/deliciously-sour',
           f'    Fichier : {JINGLE_SRC} — extrait à partir de {JINGLE_T0:.0f} s, la fin ralentie comme une bande qui cale',
           f'    (transformation du vrai enregistrement, rien de synthétisé : {JINGLE}), coupé net sur la projection de Max.']
    open(p, 'a', encoding='utf-8').write('\n'.join(add) + '\n')


if __name__ == '__main__':
    kit.run(_build_et_mesure, NOM, fondu=(0, 0), titre='scène 4 — Expulsés')
    credit_jingle()
    credit_musique()
