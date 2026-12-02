"""SCÈNE 21 « /ban » — 41 s (27:58 -> 28:39), le toit de la tour à l'aube (rose et or). Triomphe calme.
Fiche : story/structure.md §4 (scène 21) ; elle enchaîne sur la scène 20 (dernier coup à 209,2 s de SA musique, compte à
rebours figé à 00:03, Evan doré, Metallix fendu qui crache des étincelles). Dialogues posés (kit.TEMPO_DIALOGUE = 1,3,
kit.PAUSE_DIALOGUE = 15 : consigne « rapide pour les combats, pas pour les dialogues »).

  0,0   la fin de SA musique (evan_erzo_vs_metallix_3m32 de 210,2 s à la fin, sans fondu d'entrée) : Metallix, debout, abîmé,
        tombe à genoux ; le cadran du toit et la pastille restent figés sur 00:03 ; le ciel est encore fissuré
  2,9   silence, le vent : le noyau s'éteint (étincelles)
  4,3   LE SCAN DU SERVEUR, BLEU (l'interface des héros) : « METALLIX / MEMBRE / AUCUN RÔLE » — « MENACE : NÉGLIGEABLE »
  7,4   Erzo : « Négligeable. »
  9,7   Metallix : « Ils… finissent toujours… par partir. » — les notifications d'arrivée répondent pendant qu'il parle
  13,3  Evan regarde la cour (de dos) ; 15,1 la cour pleine, vue d'en haut, des gens arrivent encore
  17,1  Evan : « Pas ceux-là. »  ->  19,3 « /ban Metallix »  ->  21,2 « Metallix a été banni du serveur. »  ; pixels gris
  24,5  Darky : « Bon débarras. »
  26,7  le ciel se répare (fissures qui se referment, reflet doré) ; 28,7 Evan redevient bleu
  30,5  la liste des salons : des trous (#bienvenue, #règles, #annonces, #best-of, #memes) ; #bienvenue s'éclaire
  34,0  Hanane regarde ce trou-là, puis fait un petit signe de tête à Evan ; Evan répond oui de la tête
  37,9  plan final : la bande de dos, face à l'aube et à la cour ; fondu au noir (la scène 22 est le lendemain)
Musique : la fin de SA musique, puis silence et vent ; « Leap Into Eternity » (Matthew Pablo, CC-BY 3.0) entre en douceur
sur le ban (fiche : « silence, le vent, puis Leap Into Eternity en douceur »).

  python3 -I scenes/s21_ban.py            -> out/film/s21.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s21_ban.py build      construction + timeline + crédits
  python3 -I scenes/s21_ban.py png [f…]   images de contrôle + planche-contact
"""
import os, sys, json, math, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop  # noqa: F401  (avant kit : ordre d'enregistrement des décors)
from engine import kit, decor_tour as dt, decor_ecole as de, ui as _ui
from engine import s19_retour as R19          # noqa: F401  (ui s19_notif, s19_saisie, s19_bandeau, s19_compteur ; fx s19_foule)
from engine import s07_de_dos as X07          # noqa: F401  (fx s07_dissout : un banni part en pixels gris)
from engine import s20_final as F20           # compte_ui (pastille « SUPPRESSION : 00:03 ») — sans register() (pas d'écriture)
from engine import s21_ban as B
from engine.director import FPS
from engine.gfx import W, H, ease

B.register()
kit.TEMPO_DIALOGUE = 1.3          # consigne : rapide pour les combats, PAS pour les dialogues
kit.PAUSE_DIALOGUE = 15
_ui.UI['s20_compte'] = F20.compte_ui

NOM = 's21'
N = 1240
WORK = os.path.join(ROOT, 'work', 's21')
MUS = 'assets/music/evan_erzo_vs_metallix_3m32.wav'
MUS_T0 = 210.2
LEAP = 'assets/music/libres/06_tristesse_perte/leap_into_eternity_live_orchestra.mp3'

GRADE_AUBE = dict(sat=1.12, con=1.4, mul=(0.66, 0.64, 0.68), curve=0.5, pivot=0.5, shadows=(18, 0, 4), highlights=(-10, 10, 18),
                  floor=(0.5, 0.72, (30, 8, 18)))          # l'étalonnage « aube » de la scène 20 (continuité)
GRADE_POST = dict(kit.GRADE_POST)
RIM_AUBE = dict(color='#ffd8b0', amt=0.55, light=(0.6, 1.0), width=1, halo=0.14, keep_outline=True)

# places sur le toit (cadran au sol, rebord au fond d = 300, la cour en contrebas derrière) : Metallix à genoux au centre,
# les héros en demi-cercle (profondeur étagée)
X = dict(metallix=0.0, evan=60.0, erzo=102.0, hanane=142.0, sasaki=180.0, ink=-60.0, luna=-100.0, ashura=-140.0, darky=-184.0)
DP = dict(metallix=0.0, evan=0.0, erzo=12.0, hanane=26.0, sasaki=40.0, ink=12.0, luna=26.0, ashura=40.0, darky=52.0)

# temps forts (images)
F_KNEEL = 34
F_SCAN = 130
F_ERZO = 225
F_MET = 294
F_NOTIF0 = 350
F_DOS = 398
F_COUR = 452
F_EVAN = 514
F_CMD = 580
F_BAN = 636
F_DISS = F_BAN + 4
F_DARKY = F_BAN + 99
F_CIEL = 800
F_BLEU = F_CIEL + 62
F_SALONS = F_BLEU + 52
F_HANANE = F_SALONS + 106
F_FIN = F_HANANE + 116


# ------------------------------------------------------------------------------------------- musique de la scène
def musique_composee():
    """la fin de SA musique (210,2 s -> fin, sans fondu d'entrée) puis silence, puis « Leap Into Eternity » en douceur au ban ;
    un seul fichier (le mixage du kit prend une seule musique) : work/s21/musique_s21_<empreinte>.wav"""
    import soundfile as sf
    import librosa
    sr = 48000
    n = int(round(N / FPS * sr))
    t_leap = F_BAN / FPS
    tag = hashlib.md5(f'{N}-{MUS_T0}-{t_leap}-v2'.encode()).hexdigest()[:8]
    out = os.path.join(WORK, f'musique_s21_{tag}.wav')
    if os.path.exists(out): return os.path.relpath(out, ROOT)
    os.makedirs(WORK, exist_ok=True)
    x, srx = sf.read(os.path.join(ROOT, MUS), dtype='float32', always_2d=True)
    assert srx == sr
    tail = x[int(MUS_T0 * sr):]
    y = np.zeros((n, 2), np.float32)
    y[:min(n, len(tail))] = tail[:n]
    lp, _ = librosa.load(os.path.join(ROOT, LEAP), sr=sr, mono=False)
    lp = np.asarray(lp, np.float32).T
    s0 = int(t_leap * sr)
    seg = lp[:n - s0]
    g = np.ones(len(seg), np.float32) * 10 ** (-2.0 / 20)
    fi = int(2.0 * sr)
    g[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    y[s0:s0 + len(seg)] += seg * g[:, None]
    sf.write(out, y, sr, subtype='FLOAT')
    return os.path.relpath(out, ROOT)


def credit_musique():
    c = None
    d = json.load(open(os.path.join(ROOT, 'assets', 'music', 'libres', 'catalog.json'), encoding='utf-8'))
    for a in d['ambiances']:
        for m in a['candidats']:
            if m['fichier'] == LEAP: c = m
    return ("1) « Hide & Seek V2 (Rage Mode) x Shock The World (Melody Version) (Mashup) » — miranaevan, made with suno (la musique "
            "de « Evan & Erzo vs Metallix », fournie par l'utilisateur) : fin du morceau, 210,2 s -> 212,8 s, sans fondu d'entrée. "
            f"2) {c['credit']} — {c['url']} — licence {c['licence']} ({c['licence_url']}) : 0 s -> {(N - F_BAN) / FPS:.1f} s, "
            f"entrée en fondu à {F_BAN / FPS:.1f} s de la scène. Montage des deux dans work/s21/musique_s21_*.wav.")


# ------------------------------------------------------------------------------------------- la scène
def build():
    D, S = kit.scene(images=N, vue=dt.bg('toit', 'aube', compte=3))
    D.bg['grade'] = dict(GRADE_AUBE)
    D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.6
    cam = D.cam
    sfx = lambda nom, vol=1.0, **k: kit.sfx(D, nom, vol, **k)
    ST = dict(compte=3, notifs=[], cvals=None, compteur=None, sparks=True)

    # ------------------------------------------------------------------ acteurs
    def acteur(cle, nom, face, pose):
        a = kit.acteur(D, cle, X[nom], face=face, d=DP[nom], pose=pose, contour=False)
        S.rim(a, **RIM_AUBE)
        return a
    M = kit.acteur(D, 'metallix', X['metallix'], face=-1, pose='endommage_etincelles', contour=False)
    S.rim(M, '#ffe6c0', amt=0.7, light=(-0.6, 1.0), width=1, halo=0.3)
    S.core(M, amt=0.55, dur=1)
    S.eyes(M, amt=0.8, dur=1)
    E = acteur('evan', 'evan', -1, 'neutre_profil'); E.skin = 'or21'          # Evan DORÉ (comme à la fin de la scène 20)
    EB = acteur('evan', 'evan', -1, 'neutre_profil'); EB.visible = False      # Evan bleu (même place)
    EA = acteur('evan_alt', 'evan', -1, 'neutre_profil_droite'); EA.visible = False   # Evan bleu, planche bis (le oui de la tête)
    K = acteur('erzo', 'erzo', -1, 'garde_profil_b')
    HN = acteur('hanane', 'hanane', -1, 'neutre_poings_sur_hanches')
    SA = acteur('sasaki', 'sasaki', -1, 'neutre_profil')
    I = acteur('ink', 'ink', 1, 'neutre')
    L = acteur('luna', 'luna', 1, 'neutre_bras_croises')
    A = acteur('ashura', 'ashura', 1, 'bras_croises')
    DK = acteur('darky', 'darky', 1, 'neutre')
    ROOF = [M, E, EB, EA, K, HN, SA, I, L, A, DK]

    kit.musique(D, musique_composee(), debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.6, credit=credit_musique())

    # ------------------------------------------------------------------ outils
    def until(f):
        return max(0, f - D.f)

    def cut(label, cx, cy, z, hc=30.0, plan='large', dur=None, douce=True, pousse=1.02, roll=0.0):
        kit._annule_triche(D)
        kit._coupe(D, plan, label, cx, cy, z, hc, dur, douce, pousse, roll)
        if plan not in ('gros', 'champ'): D.kit['cadre'] = None

    def cut_toit(label, cx, z, off=8.0, hc=30.0, plan='large', **k):
        cut(label, cx, cam.cyg(z) + off, z, hc, plan, **k)

    def toit(compte='keep'):
        if compte != 'keep': ST['compte'] = compte
        kit.decor(D, dt.bg('toit', 'aube', compte=ST['compte']))
        D.bg['grade'] = dict(GRADE_AUBE)
        D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.6
        for a in ROOF: a.visible = getattr(a, 'vis0', a.visible)

    def montre(a, on=True):
        a.vis0 = on; a.visible = on

    for a in ROOF: a.vis0 = a.visible

    def cache_toit():
        for a in ROOF:
            a.vis0 = a.visible; a.visible = False

    def gp_m(label, sx=0.64, fill=0.74, dur=None, pousse=1.03):
        """gros plan sur Metallix à genoux (cadré sur l'image affichée, pas sur sa hauteur debout)"""
        x0, x1, y0, y1 = kit.bbox(M)
        hg = y1 - y0
        z = fill * H / hg
        cut(label, (x0 + x1) / 2 - (sx - 0.5) * W / z, (y0 + y1) / 2 + 0.05 * H / z, z, hc=M.y + hg * 0.7, plan='gros',
            dur=dur, pousse=pousse)
        D.kit['cadre'] = M; D.kit['sx_parle'] = sx

    def gp(a, label, duree, autres=(), **k):
        """gros plan du kit, perso ramené au plan net (profondeur 0) ; `autres` = [(acteur, x)] écartés du cadre (triche) :
        tout est annulé au cadrage suivant"""
        kit.gros_plan(D, a, duree=duree, label=label, **k)
        D.kit['triche'][a] = (a.x, a.d); a.d = 0.0
        for (b, xb) in autres:
            D.kit['triche'][b] = (b.x, b.d); b.x = xb

    def range_ui():
        """les notifications et le compteur sortent (avant un gros plan où ils gêneraient)"""
        for e in ST['notifs']:
            if e['t0'] + e['dur'] > D.f + 5: e['dur'] = D.f - e['t0'] + 5
        c = ST['compteur']
        if c is not None:
            c['dur'] = D.f - c['t0'] + 6
            tween_p(c, 'alpha', 0.0, 5)
        ST['compteur'] = None

    def notif(nom=None, who=None, texte='a rejoint le serveur', col=None, dur=80, vol=0.4):
        for e in ST['notifs']:
            if e['t0'] + e['dur'] > D.f:
                sl = e['p']['slot'] + 1
                e['p']['slot'] = sl; e['p']['moves'] = e['p']['moves'] + [(D.f, sl)]
        p = dict(texte=texte, f0=D.f, moves=[(D.f, 0)], slot=0, nmax=3.2)
        if who: p['who'] = who
        if nom: p['nom'] = nom
        if col: p['col'] = col
        e = D.ui('s19_notif', dur, **p)
        ST['notifs'].append(e)
        sfx('tech/notifications/pop_instrument_01', vol)
        return e

    def compteur(v, dur=None):
        if ST['compteur'] is None:
            ST['cvals'] = [(D.f, v)]
            ST['compteur'] = D.ui('s19_compteur', dur, vals=list(ST['cvals']), f0=D.f, size=44, gold=0.0)
            return
        ST['cvals'] = ST['cvals'] + [(D.f, v)]
        ST['compteur']['p']['vals'] = ST['cvals']

    def etincelles():
        """le corps fendu crache des étincelles (tâche de fond, tant qu'il est là)"""
        rr = np.random.default_rng(2121)
        k = 0
        while True:
            if ST['sparks'] and M.visible:
                if k % 11 == 0:
                    D.fx('sparks', 16, 'over', attach=M, off='core', n=int(rr.integers(5, 11)), speed=float(rr.uniform(0.4, 0.8)),
                         scheme='red' if rr.random() < 0.6 else 'gold', ang=float(rr.uniform(40, 140)), spread=70)
                if k % 37 == 5:
                    D.fx('puff', 26, 'over', attach=M, off=(float(rr.uniform(-6, 6)), 18.0), kind='smoke_m', scale=0.35, vy=0.25, alpha=0.5)
            k += 1
            yield 1

    def tween_p(e, key, v1, n):
        v0 = e['p'].get(key, 0.0)

        def g():
            for i in range(1, n + 1):
                e['p'][key] = v0 + (v1 - v0) * ease(i / n, 'io'); yield 1
        kit.maintenant(D, g(), 'fx')

    # ------------------------------------------------------------------ foule (la cour pleine, vue d'en haut)
    rr = np.random.default_rng(21)
    GENS = []
    for j in range(150):
        late = j >= 138
        GENS.append(dict(x=float(rr.uniform(-420, 760)), d=float(rr.uniform(-40, 560)),
                         f=(F_COUR + 2 + int(rr.integers(0, 40)) if late else -300), col=R19.PNJ_COLS[j % 8],
                         forme=int(rr.integers(0, 3)), face=int(rr.choice([-1, 1])), h=float(rr.uniform(26, 32))))

    # ================================================================== LE DÉROULÉ
    def main():
        D.go(etincelles(), 'fx')
        sfx('ambiance/vent/vent_parc_01', 0.55, dur=(F_CIEL + 40 - 8) / FPS, fi=1.2, fo=1.5, f=8)
        sfx('ambiance/vent/vent_foret_01', 0.5, dur=(N - F_CIEL) / FPS, fi=1.5, fo=1.0, f=F_CIEL)
        hud = D.ui('s20_compte', 76, sec=3, frozen=True, alpha=1.0)

        # ---- S1 : il est encore debout, fendu ; la fin de SA musique
        M.jit = 0.5
        gp_m('S1 Metallix debout, abîmé (00:03 figé)', sx=0.5, fill=0.62, dur=34, pousse=1.04)
        sfx('puissance/electricite/court_circuit_02', 0.6, at=M)
        yield until(F_KNEEL - 6)
        sfx('puissance/metal/metal_crissement_01', 0.35, at=M)
        yield until(F_KNEEL)

        # ---- S2 : le toit, large : il tombe à genoux (défaite) ; le ciel est encore fissuré
        M.jit = 0.0
        M.pose('accroupi_de_face'); M.face = 1
        M.y = 7.0
        D.go(D.move(M, y=0.0, dur=4, e='in'))
        cut_toit('S2 le toit à l\'aube : Metallix à genoux', 0.0, 4.2, off=14, hc=36, dur=52, pousse=1.025)
        D.fx('s21_ciel', 52, 'under', seed=21, n=6, amt=0.75)
        yield 4
        D.fx('puff', 22, 'over', x=M.x + 10, y=0, kind='dust_m', vx=1.0, scale=0.8)
        D.fx('puff', 22, 'over', x=M.x - 10, y=0, kind='dust_m', flip=True, vx=-1.0, scale=0.8)
        D.fx('debris', 18, 'over', x=M.x, y=2, n=6, speed=2.5, pal='metal', spread=120)
        cam.shake(10, 8)
        sfx('combat/metal/metal_chute_01', 0.9, at=M)
        sfx('combat/chutes/chute_corps_sourde_01', 0.6, at=M)
        K.pose('serieux_3_4')
        yield until(56)
        tween_p(hud, 'alpha', 0.0, 18)
        yield until(86)

        # ---- S3 : le noyau s'éteint
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        z3 = 30.0
        cut('S3 TGP : le noyau s\'éteint', M.x + M.face * cxc + 6, M.y + cyc + 2, z3, hc=M.y + cyc, plan='gros', dur=44, pousse=1.05)
        sfx('puissance/electricite/court_circuit_03', 0.7, at=M)

        def noyau():
            seq = [0.55, 0.9, 0.2, 0.75, 0.1, 0.5, 0.05, 0.25, 0.0]
            for v in seq:
                M.core['amt'] = v; yield 3
            M.core['dark'] = 1.0
            M.core['amt'] = 0.0
        kit.maintenant(D, noyau(), 'fx')
        D.fx('sparks', 20, 'over', attach=M, off='core', n=18, speed=0.9, scheme='red', ang=70, spread=120)
        yield 22
        S.eyes(M, amt=0.0, dur=10)
        sfx('puissance/charge/descente_puissance_02', 0.6, at=M)
        yield until(F_SCAN)

        # ---- S4 : LE SCAN DU SERVEUR (bleu) : « MENACE : NÉGLIGEABLE »
        ST['sparks'] = True
        x0, x1, y0, y1 = kit.bbox(M)
        z4 = 9.0
        cut('S4a le scan bleu du serveur', M.x + 0.16 * W / z4, (y0 + y1) / 2 + 0.02 * H / z4, z4, hc=30, plan='insert', dur=52, pousse=1.03)
        sc = D.fx('s21_scan', F_ERZO - 3 - F_SCAN, 'top', attach=M, off=(0.0, (y1 - y0) / 2), w=(x1 - x0) + 4, h=(y1 - y0) + 4,
                  t_card=20, lines=['METALLIX', 'MEMBRE', 'AUCUN RÔLE'], threat='MENACE : NÉGLIGEABLE', t_threat=60, side='d')
        sc['keep'] = True
        sfx('tech/scan/scanner_rapide_01', 0.7)
        yield 20
        sfx('tech/clavier/bouton_interface_03', 0.6)
        for k in range(3):
            yield 6
            sfx('tech/clavier/bouton_interface_05', 0.5)
        yield until(F_SCAN + 52)
        z4b = 12.5
        cut('S4b MENACE : NÉGLIGEABLE', M.x + 0.30 * W / z4b, (y0 + y1) / 2 + 0.03 * H / z4b, z4b, hc=30, plan='insert', dur=43, pousse=1.04)
        yield until(F_SCAN + 60)
        sfx('tech/notifications/ding_instrument_grave_01', 0.8)
        cam.shake(5, 6)
        yield until(F_ERZO - 3)

        # ---- S5 : Erzo — « Négligeable. »
        gp(K, 'S5 GP Erzo : Négligeable.', F_MET - 2 - D.f)
        yield 3
        yield kit.replique(D, 'erzo', 'Négligeable.', pose='ouvre_un_oeil', apres='pensif_profil_poing_menton')
        yield until(F_MET - 2)

        # ---- S6 : Metallix — « Ils… finissent toujours… par partir. » ; les arrivées répondent
        gp_m('S6 GP Metallix à genoux', sx=0.64, fill=0.72, dur=F_DOS - D.f, pousse=1.04)
        yield 2
        kit.replique(D, 'metallix', 'Ils… finissent toujours… par partir.')
        yield until(F_NOTIF0)
        compteur('1 024')
        notif('Kévin', col=R19.PNJ_COLS[0])
        yield until(F_NOTIF0 + 16)
        notif('Inès', col=R19.PNJ_COLS[1]); compteur('1 025')
        yield until(F_DOS)

        # ---- S7 : Evan se tourne vers la cour (de dos)
        E.pose('de_dos')
        zc = 7.0
        cut('S7 Evan de dos : il regarde la cour', E.x + 0.16 * W / zc, (0.90 * H - H / 2) / zc, zc, hc=40, plan='large', dur=F_COUR - F_DOS,
            pousse=1.03)
        D.kit['triche'][K] = (K.x, K.d); K.x = 150.0              # Erzo hors du cadre (annulé au cadrage suivant)
        yield 5
        notif('Yanis', texte='et 6 autres ont rejoint le serveur', col=R19.PNJ_COLS[2]); compteur('1 032')
        yield 18
        notif('Nina', col=R19.PNJ_COLS[3]); compteur('1 033')
        yield until(F_COUR)

        # ---- S8 : la cour pleine, vue d'en haut ; des gens arrivent encore
        cache_toit()
        kit.decor(D, de.bg('plongee', 'aube'))
        D.bg['grade'] = dict(GRADE_AUBE)
        de.cam_plongee(cam, 220, z=3.0, hauteur=540, pieds=0.64)
        kit._coupe(D, 'large', 'S8 plongée : la cour pleine', cam.cx, cam.cy, cam.z, cam.hc, F_EVAN - 2 - F_COUR, False, 1.0)
        de.cam_plongee(cam, 220, z=3.0, hauteur=540, pieds=0.64)
        cam.to(F_EVAN - 2 - F_COUR, 'lin', zmul=1.06)
        D.fx('s19_foule', F_EVAN - 2 - F_COUR, 'under', gens=GENS, f0=D.f, bg=dict(D.bg), lum=1.0, hop_from=D.f - 40)
        sfx('ambiance/foule_reactions/acclamations_foule_02', 0.45, dur=2.2, fi=0.3, fo=0.8)
        yield 6
        notif('Max', texte='et 18 autres ont rejoint le serveur', col=R19.PNJ_COLS[4]); compteur('1 052')
        yield 22
        notif('Lola', col=R19.PNJ_COLS[5]); compteur('1 053')
        yield until(F_EVAN - 2)

        # ---- S9 : Evan — « Pas ceux-là. »
        toit()
        range_ui()
        E.pose('neutre_profil'); E.face = -1
        gp(E, 'S9 GP Evan : Pas ceux-là.', F_CMD - D.f, taille=0.92, tete=0.16, hc=E.y + 8)
        D.post['bloom_gain'] = 0.22                      # Evan doré sur le ciel d'or : on retient le halo pour qu'il reste lisible
        D.fx('shade', F_CMD - D.f, 'under', y0=0.95, y1=0.0, amt=0.42, color=(70, 30, 60))
        yield 2
        kit.replique(D, 'evan', 'Pas ceux-là.', acteur=E, pose='sur_de_lui_yeux_mi_clos', apres='sur_de_lui_yeux_mi_clos')
        yield until(F_CMD)

        # ---- S10 : « /ban Metallix »
        E.pose('tend_la_main')
        D.post['bloom_gain'] = 0.5
        kit.plan_a_deux(D, E, M, duree=56, label='S10 plan à deux : /ban Metallix')
        D.ui('s19_saisie', F_BAN - F_CMD, cmd='/ban Metallix', t_type=4, t_send=24, reponse='Metallix a été banni du serveur.', t_rep=4)
        yield 4
        sfx('tech/clavier/clavier_rapide_01', 0.55, dur=0.65, fo=0.1)
        yield 20
        sfx('tech/clavier/bouton_interface_07', 0.8)
        yield until(F_BAN)

        # ---- S11 : banni ; il part en pixels gris
        cut_toit('S11a Metallix a été banni du serveur.', M.x + 8, 7.0, off=4, hc=30, dur=48, pousse=1.04)
        D.ui('s19_bandeau', 50, texte='Metallix a été banni du serveur.', sous='/ban — par Evan (propriétaire)', style='serveur',
             y=H * 0.30)
        sfx('tech/notifications/jingle_metallophone_01', 0.6)
        yield until(F_DISS)
        ST['sparks'] = False
        diss = D.fx('s07_dissout', N - D.f, 'over', key='metallix', gk=M.gk, faces=M.faces, x=M.x, y=0.0, face=M.face, f0=D.f,
                    keys=[(D.f - 1, 0.0), (D.f + 14, 0.08), (D.f + 60, 0.55), (D.f + 96, 1.0)],
                    life=44.0, rise=0.45, drift=0.05, glitch=0.6, shadow=0.35, glow=0.35, desat=0.15)
        diss['keep'] = True
        montre(M, False)
        sfx('puissance/teleportation/magie_resonance_01', 0.7, at=M, dur=4.0, fo=1.5)
        sfx('tech/glitch/interference_hf_02', 0.3, dur=1.0, fo=0.4)
        yield until(F_BAN + 48)
        cut_toit('S11b il part en pixels', M.x, 11.0, off=-6, hc=26, plan='insert', dur=51, pousse=1.05)
        sfx('puissance/teleportation/magie_scintille_02', 0.5, at=M)
        yield until(F_DARKY - 3)

        # ---- S12 : Darky — « Bon débarras. »
        gp(DK, 'S12 GP Darky : Bon débarras.', F_CIEL - D.f, autres=[(A, -122.0)])
        yield 3
        kit.replique(D, 'darky', 'Bon débarras.', pose='sourire_moqueur', apres='neutre')
        yield until(F_CIEL)

        # ---- S13 : le ciel se répare ; Evan redevient bleu
        D.stop_fx(diss)
        toit(compte=None)                     # le compte à rebours a quitté le cadran avec lui
        z13a = 4.4
        cut('S13a le ciel se répare', 0.0, (0.94 * H - H / 2) / z13a, z13a, hc=22, plan='large', dur=62, pousse=1.03)
        D.fx('s21_ciel', 62, 'under', seed=21, n=7, amt=1.0, repair_t0=8, repair_t1=46)
        D.fx('motes', 62, 'screen', n=26, kind='dust', wind=(0.8, -0.3), size=0.6, alpha=0.5, fadein=8, fadeout=10)
        sfx('puissance/teleportation/magie_scintille_03', 0.55, f=D.f + 6)
        sfx('ambiance/matin/oiseaux_aube_01', 0.5, dur=(N - D.f) / FPS, fi=2.0, fo=1.0)
        yield until(F_BLEU)
        EB.x, EB.d, EB.face = E.x, E.d, -1
        EB.pose('sur_de_lui_yeux_mi_clos'); E.pose('sur_de_lui_yeux_mi_clos'); montre(EB, True)
        EB.alpha = 0.0                        # fondu enchaîné : l'or s'en va, le bleu revient (EB est dessiné par-dessus)
        z13 = 13.0
        cut('S13b Evan redevient bleu', E.x - 0.08 * W / z13, cam.cyg(z13) + 12, z13, hc=26, plan='insert', dur=52, pousse=1.03)
        yield 8
        D.go(D.tween(E, 'alpha', 0.0, 26, 'io'))
        D.go(D.tween(EB, 'alpha', 1.0, 26, 'io'))
        D.fx('sparks', 30, 'over', x=E.x, y=E.y + 14, n=26, speed=0.7, scheme='gold', ang=90, spread=140, g=-0.02)
        D.fx('rays', 30, 'over', x=E.x, y=E.y + 16, n=10, len=60, color=(120, 220, 255), alpha=0.35, spin=0.01, fadein=6, fadeout=14)
        sfx('puissance/charge/descente_puissance_01', 0.5, at=E)
        yield 30
        montre(E, False); E.alpha = 1.0
        yield until(F_SALONS)

        # ---- S14 : la liste des salons — des trous
        kit._coupe(D, 'insert', 'S14a la liste des salons : des trous', cam.cx, cam.cy, cam.z, 30.0, 56, False, 1.0)
        msgs = [('ban', 'Metallix a été banni du serveur.', "Aujourd'hui à 06:02"), ('join', 'Clara a rejoint le serveur.', '06:02'),
                ('join', 'Lucas a rejoint le serveur.', '06:02'), ('join', 'Mehdi et 23 autres ont rejoint le serveur.', '06:03')]
        D.ui('s21_salons', 56, messages=msgs, t_msgs=4, zoom=1.0, pousse=0.0009, foc=(0.0, 380.0))
        sfx('tech/clavier/souris_clic_01', 0.5)
        yield until(F_SALONS + 56)
        kit._coupe(D, 'insert', 'S14b le trou de #bienvenue', cam.cx, cam.cy, cam.z, 30.0, 50, False, 1.0)
        D.ui('s21_salons', 50, messages=[], t_focus=8, zoom=1.55, pousse=0.0010, foc=(20.0, 30.0))      # tout tient dans l'image
        yield until(F_HANANE)

        # ---- S15 : Hanane regarde ce trou-là, puis un petit signe de tête à Evan ; Evan répond oui
        toit()
        # après le ban : on se resserre (la place de Metallix est vide)
        EA.x, EA.d, EA.face = 30.0, 0.0, 1
        HN.x, HN.d, HN.face = 68.0, 0.0, -1
        K.x, K.d = 112.0, 14.0
        montre(EB, False); montre(E, False)
        montre(EA, True); EA.pose('neutre_profil_droite')
        HN.pose('yeux_fermes')
        gp(HN, 'S15a GP Hanane : le trou de #bienvenue', 50, autres=[(EA, 0.0)])
        yield 30
        HN.pose('neutre_poings_sur_hanches')
        yield until(F_HANANE + 50)
        kit.plan_a_deux(D, EA, HN, duree=F_FIN - D.f, label='S15b Hanane, signe de tête ; Evan : oui')
        yield 14
        HN.pose('yeux_fermes')                     # le petit signe de tête
        yield 9
        HN.pose('regard_en_coin')
        yield 3
        HN.pose('neutre_poings_sur_hanches')
        yield 8
        EA.play('hoche_la_tete_oui', fps=6, loop='once')
        yield until(F_FIN)

        # ---- S16 : la bande de dos, face à l'aube et à la cour
        for a, xx, dd, pose in ((EB, 0.0, 40.0, 'de_dos'), (HN, 34.0, 44.0, 'de_dos'), (K, -34.0, 42.0, 'de_dos'),
                                (I, -70.0, 50.0, 'de_dos'), (L, 68.0, 52.0, 'de_dos'), (A, -106.0, 58.0, 'dos_tourne'),
                                (SA, 102.0, 58.0, 'de_dos_debout'), (DK, -146.0, 64.0, 'de_dos')):
            a.x, a.d, a.face = xx, dd, 1
            a.pose(pose)
        montre(EA, False); montre(E, False); montre(EB, True)
        zf = 4.6
        cut('S16 final : de dos, face à l\'aube', -10.0, (0.80 * H - H / 2) / zf, zf, hc=34, plan='large', dur=N - F_FIN, douce=False)
        cam.to(N - F_FIN, 'io', zmul=1.06, cy=cam.cy + 6)
        D.fx('motes', N - F_FIN, 'screen', n=30, kind='dust', wind=(0.6, -0.25), size=0.6, alpha=0.45, fadein=10)
        yield until(N)

    D.run(main())
    stats(D)
    return D


def stats(D):
    tl = D.kit['tl']
    cs = sorted(c['image'] for c in tl['coupes'])
    n = D.N
    tl['duree_s'] = round(n / FPS, 3)
    tl['contacts'] = len(tl['impacts'])
    tl['contacts_par_s'] = round(len(tl['impacts']) / (n / FPS), 3)
    tl['coupes_par_min'] = round(len([c for c in cs if c > 0]) / (n / FPS / 60), 1)
    shots = [b - a for a, b in zip(cs, cs[1:] + [n])]
    tl['plan_moyen_s'] = round(float(np.mean(shots)) / FPS, 2)
    tl['plan_max_s'] = round(max(shots) / FPS, 2)
    rs = sorted(tl['repliques'], key=lambda r: r['image'])
    print(f"s21 : {n} images ({n / FPS:.1f} s), {len(cs)} plans (moyenne {tl['plan_moyen_s']} s, max {tl['plan_max_s']} s), "
          f"{tl['coupes_par_min']} coupes/min, {tl['contacts']} contacts, {len(rs)} répliques")


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 16), titre='Scène 21 « /ban »')
