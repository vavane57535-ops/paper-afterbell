"""SCÈNE 16 « Illisibles » (story/structure.md §4) — fiche 45 s ; ~54 s depuis les dialogues posés (TEMPO 1,3 / pause 0,5 s),
compte à rebours 07:55 -> 07:10 (fin pile à la dernière image).
Les ruines de la cour (engine/decor_tour.py, vue « ruines », ciel violet fissuré lumineux, le cadran de la tour au fond qui
décompte, calculé à partir du numéro d'image). Montée, frissons : la force cachée d'Erzo et d'Hanane (R3 : ce qui ne vient
pas d'un rôle, Metallix ne le lit pas).

  A  « Attendez… » : Sasaki comprend (souvenirs en vue scanner : « AUCUNE DONNÉE », puis « CIBLE INTROUVABLE » sur Hanane et
     sur Erzo : les cages ne pouvaient pas les viser) ; Luna : « "Négligeable"… il vous a même pas regardés. »
  B  le plan (Hanane le mène) : Erzo et elle sur le toit ; Ashura et Luna emmènent Sasaki dans la tour ; « Et moi ? » ;
     « Toi, il te lit… » ; « …Ok. Cette fois, je suis. »
  C  le réveil : face à face, yeux fermés, les cailloux tremblent ; « Ça fait longtemps… » ×2 ; Erzo frappe le sol des deux
     poings (fissures orange, cailloux en lévitation, aura de force orange, vent) ; Hanane bondit, disparaît dans un flash
     blanc et réapparaît crépitante d'éclairs verts ; ILS SE LÈVENT ENSEMBLE (écran partagé) ; Erzo entrechoque ses poings :
     l'onde souffle tous les cailloux ; « …Vous êtes des monstres. » ; rire de victoire ; de dos face à la tour, ils partent.
Musique : « Heroic Demise » (Matthew Pablo, CC-BY 3.0), extrait calé pour que le grand coup de timbale (198,12 s)
tombe sur les poings entrechoqués ; les percussions (séparées du reste par HPSS, enregistrement d'origine remixé) sont
presque absentes pendant la concentration puis reviennent une à une (préparé dans work/s16/).

  python3 -I scenes/s16_illisibles.py          -> out/film/s16.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s16_illisibles.py build    construction + timeline + crédits
  python3 -I scenes/s16_illisibles.py png [f…] images de contrôle + planche-contact
"""
import os, sys, math, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import kit, decor_tour as dt
from engine import s02_match as _s02          # noqa: F401  (enregistre l'effet 's02_force')
from engine import s16_illisibles as _s16     # noqa: F401  (enregistre les effets 's16_*')
from engine.director import FPS
from engine.gfx import W, H, hexc

NOM = 's16'
# Tempo des dialogues (consigne : « rapide pour les combats, PAS rapide pour les dialogues, rallonge un peu »)
kit.TEMPO_DIALOGUE = 1.3
kit.PAUSE_DIALOGUE = 15
P = kit.PAUSE_DIALOGUE                # respiration après chaque réplique (déjà dans ce que renvoie kit.replique)
LECTURE = 1.1                         # les durées d'affichage données à la main (mesurées dans ses vidéos) × 1,1
                                      # (avec la pause : ~+30 % sur le temps de dialogue ; l'action garde son rythme)


def T(d):
    """durée d'affichage d'une réplique (images) : mesure d'origine × LECTURE"""
    return int(round(d * LECTURE))


DEPART = 475                          # secondes au compte à rebours à l'image 0 (07:55)
CR_S = 45                             # le compte à rebours descend de 45 s sur la scène : 07:55 -> 07:10 pile à la fin
MUS = 'assets/music/libres/08_espoir_remontee/heroic_demise.mp3'
ACCENT = 198.12                       # grand coup grave du morceau (s) -> image des poings entrechoqués
CREDIT = ('« Heroic Demise [Updated Version] » par Matthew Pablo (www.matthewpablo.com) — CC-BY 3.0, OpenGameArt — '
          'https://opengameart.org/content/heroic-demise-updated-version')
WORK = os.path.join(ROOT, 'work', 's16')

# images clés du réveil (tout le reste s'y cale) ; les dialogues A-B durent F_POS images (vérifié au build)
F_POS = 951          # plan large : Erzo et Hanane s'avancent au centre
F_CONC = F_POS + 30  # face à face, yeux fermés : les cailloux tremblent
F_PUNCH = F_CONC + 30 + (T(74) + P) + (T(79) + P) + 1 + 14 + 7    # les deux poings d'Erzo dans le sol
F_SAUT = F_PUNCH + 46     # Hanane bondit
F_FLASH = F_PUNCH + 54    # flash blanc (2 images)
F_REAPP = F_PUNCH + 62    # elle réapparaît, crépitante ; écran partagé : ils se lèvent ensemble
F_HERO = F_PUNCH + 94     # plan héroïque
F_CLASH = F_PUNCH + 120   # poings entrechoqués (contact)
F_BURST = F_PUNCH + 127   # les cailloux sont soufflés
N = F_BURST + 195 + T(56) + P   # fin : souffle 25 + « monstres » + rire 38 + de dos 72 + cadran 59 (~54,3 s)

# places (x monde) au début (raccord avec la fin de la scène 15)
X = dict(hanane=-150.0, evan=-78.0, luna=-4.0, sasaki=58.0, ashura=122.0, erzo=160.0)
RIM = dict(color='#efd2ff', amt=0.5, light=(-0.35, 1.0), width=1, halo=0.12, keep_outline=True)
RIM_FORCE = dict(color='#ffc27a', amt=0.8, light=None, width=1, halo=0.45, halo_color='#ff8a2a', keep_outline=True)
RIM_ECLAIR = dict(color='#c8ffb0', amt=0.4, light=None, width=1, halo=0.3, halo_color='#4cff6a', keep_outline=True)
GRADE_BG = dict(kit.GRADE_BG); GRADE_BG['sat'] = 1.06; GRADE_BG['mul'] = (0.76, 0.73, 0.73)


def sec_a(f):
    """secondes au compte à rebours à l'image f : 07:55 à l'image 0, 07:10 à l'image N (la scène 17 démarre à 07:10) ;
    la scène dure un peu plus que 45 s depuis que les dialogues sont posés : l'horloge est étirée sur toute la scène"""
    return max(0, int(math.ceil(DEPART - f * CR_S / N - 1e-6)))


def musique_s16(ofs, dur_s, perc_keys, version=1):
    """extrait de « Heroic Demise » depuis ofs s ; les percussions (HPSS sur l'enregistrement) suivent perc_keys
    [(s, gain), …] ; le reste (original - percussions) est intact : à gain 1 on retrouve l'original. -> work/s16/…wav"""
    import soundfile as sf, librosa
    key = hashlib.md5(json.dumps([round(ofs, 3), dur_s, perc_keys, version]).encode()).hexdigest()[:10]
    out = os.path.join(WORK, f'musique_{key}.wav')
    if os.path.exists(out): return os.path.relpath(out, ROOT)
    os.makedirs(WORK, exist_ok=True)
    y, sr = sf.read(os.path.join(ROOT, kit._musique_48k(MUS)), dtype='float32')
    if y.ndim == 1: y = np.stack([y, y], 1)
    a = int(round(ofs * sr)); n = int(round((dur_s + 2.0) * sr))
    seg = y[a:a + n].copy()
    if len(seg) < n: seg = np.concatenate([seg, np.zeros((n - len(seg), 2), np.float32)])
    ts = np.arange(n) / sr
    kx = [k[0] for k in perc_keys]; ky = [k[1] for k in perc_keys]
    g = np.interp(ts, kx, ky).astype(np.float32)
    outy = np.zeros_like(seg)
    for ch in range(2):
        S_ = librosa.stft(seg[:, ch], n_fft=4096, hop_length=1024)
        _, Pm = librosa.decompose.hpss(S_, margin=1.0)
        p = librosa.istft(Pm, hop_length=1024, length=n).astype(np.float32)
        outy[:, ch] = (seg[:, ch] - p) + p * g
    sf.write(out, outy, sr, subtype='FLOAT')
    return os.path.relpath(out, ROOT)


def cadran_cy(z, hc, frac=0.45):
    """cy de caméra qui met le cadran de la tour (au fond de la cour) à `frac` de la hauteur de l'image (projection du décor)"""
    from engine import decor_ecole as de
    T = de.TOUR
    lo, hi = -3000.0, 3000.0
    for _ in range(70):
        m = (lo + hi) / 2
        P = de.Proj(dict(cx=0.0, cy=m, z=z, roll=0.0, hc=hc, shx=0.0, shy=0.0), 'ruines', 1.0, W, H, 0.0, 0.0)
        if P.pt(0.0, T['hor_y'], T['d'])[1] > H * frac: hi = m
        else: lo = m
    return round(m, 2)


def build():
    D, S = kit.scene(images=N, vue=dt.bg('ruines', 'violet', compte=DEPART))
    cam = D.cam
    st = dict(sec=None)
    M = {}

    def fond():
        s = sec_a(D.f)
        st['sec'] = s
        kit.decor(D, dt.bg('ruines', 'violet', compte=s))
        D.bg['grade'] = dict(GRADE_BG)
        D.post['vignette'] = 0.55
    fond()

    def acteur(cle, x, face, pose, visible=True):
        a = kit.acteur(D, cle, x, face=face, pose=pose, contour=False)
        S.rim(a, **RIM)
        a.visible = visible
        return a

    HN = acteur('hanane', X['hanane'], 1, 'neutre_poings_sur_hanches')
    E = acteur('evan_alt', X['evan'], 1, 'neutre_profil_droite')
    EB = acteur('evan', X['evan'], 1, 'de_dos', False)            # Evan de dos / qui court vers la tour (planche principale)
    L = acteur('luna', X['luna'], -1, 'neutre_bras_croises')
    SA = acteur('sasaki', X['sasaki'], -1, 'idee_index_leve')
    A = acteur('ashura', X['ashura'], -1, 'neutre_tete_haute')
    K = acteur('erzo', X['erzo'], -1, 'neutre_3_4_bras_le_long')
    TOUS = [HN, E, EB, L, SA, A, K]
    GROUPE = [HN, E, L, SA, A, K]

    def show(*acts):
        for a in TOUS: a.visible = a in acts

    sfx = lambda nom, vol=1.0, **k: kit.sfx(D, nom, vol, **k)

    # ------------------------------------------------------------------ tâches de fond
    def horloge():
        while True:
            if sec_a(D.f) != st['sec']:
                old = D.bg
                fond()
                for k in ('dof', 'blur_x', 'dim'):
                    if k in old: D.bg[k] = old[k]
            yield 1
    D.go(horloge(), 'fx')

    def poussiere():
        e = D.fx('motes', N, 'over', n=24, kind='dust', wind=(2.5, 0.4), cols=[hexc('#d8c8e8'), hexc('#a898c0'), hexc('#f0e0f0')],
                 size=1.0, alpha=0.42, fadein=8, fadeout=10)
        e['keep'] = True
        yield 1
    kit.maintenant(D, poussiere())

    def each(n, fn, cat='fx'):
        def g():
            for i in range(n):
                fn(i)
                yield 1
        return kit.maintenant(D, g(), cat)

    def keep(e):
        e['keep'] = True
        return e

    def cut(plan, label, cx, cy, z, hc=30.0, duree=None, douce=True, pousse=1.03, dof=None):
        r = kit._coupe(D, plan, label, cx, cy, z, hc, duree, douce, pousse)
        if dof is not None: D.bg['dof'] = dof                  # le cadran au fond, net (sinon flou de profondeur)
        else: D.bg.pop('dof', None)
        if plan not in ('gros', 'champ'): D.kit['cadre'] = None
        return r

    def gp(a, taille=1.2, tete=0.10, cote='auto', pousse=1.03, duree=None, hc=None):
        D.bg.pop('dof', None)
        return kit.gros_plan(D, a, taille=taille, tete=tete, cote=cote, pousse=pousse, duree=duree, hc=hc, label='GP ' + a.char)

    def tgp(a, taille=1.7, tete=0.07, cote='auto', pousse=1.035, duree=None, hc=None):
        D.bg.pop('dof', None)
        return kit.gros_plan(D, a, taille=taille, tete=tete, cote=cote, pousse=pousse, duree=duree, hc=hc, label='TGP ' + a.char)

    def until(f):
        return max(0, f - D.f)

    def souvenir(a, texte, n, lock=True, size=92, msg_y=0.20):
        """INSERT souvenir en vue scanner de Metallix (rouge, glitch) : il n'arrive pas à les lire / les viser"""
        gp(a, taille=1.1, duree=n, pousse=1.05)
        D.kit['tl']['coupes'][-1]['label'] = f'INSERT souvenir scanner : {a.char} « {texte} »'
        D.glitch(2, 0.9)
        S.scan(n, target=a, lock_at=6 if lock else n + 9, start=(-150.0, 80.0),
               msg=dict(text=texte, mode='glitch', size=size, y=msg_y, plate=True), glitch_at=(n - 3, n - 2),
               visor=True, wave=False, gauge=False, radar=False, tint=0.55, max_s=1.6)
        sfx('tech/glitch/interference_hf_04', 0.32, dur=n / FPS, fi=0.02, fo=0.12)
        sfx('tech/bips/erreur_buzz_jeu_01', 0.34, f=D.f + (8 if lock else 5))

    def crepite(a, n, k=1.0, every=2, wmax=10.0):
        """Hanane : éclairs verts et blancs qui crépitent autour d'elle (attachés : ils la suivent, y compris en écran partagé)"""
        def f(i):
            if i % every: return
            D.fx('s16_arc', 2, 'over', attach=a, off=(0.0, a.mid * 1.05), r=a.sh.stand_h * 0.62 * k, n=2 if k < 1.2 else 3,
                 scheme='green' if i % (3 * every) else 'white', wmax=wmax)
        return each(n, f)

    def tremble(a, n, amp=0.8):
        return each(n, lambda i: setattr(a, 'jit', amp))

    # ------------------------------------------------------------------ la scène
    def main():
        # vent continu sur toute la scène (fichiers de 25 s : relais en fondu croisé)
        sfx('ambiance/vent/vent_fort_village_01', 0.30, dur=25.0, fi=0.3, fo=2.0)
        sfx('ambiance/vent/vent_fort_arbres_01', 0.30, f=int(23.0 * FPS), dur=25.0, fi=2.0, fo=2.0)
        sfx('ambiance/vent/vent_fort_village_01', 0.30, f=int(46.0 * FPS), start=4.0, dur=N / FPS - 46.0, fi=2.0, fo=1.0)
        sfx('puissance/grondements/grondement_sol_04', 0.15, dur=8.0, fi=0.5, fo=3.0)

        # ============================================================ A. « Attendez… »
        show(*GROUPE)
        gp(SA, taille=1.2, duree=T(40) + P)
        yield kit.replique(D, 'sasaki', 'Attendez…', pose='idee_index_leve_parle', dur=T(40), voix=2)
        # il se tourne vers Erzo et le montre
        SA.face = 1; SA.pose('pointe_du_doigt_parle')
        K.pose('main_au_menton_3_4')
        A.face = 1; A.pose('neutre')
        kit.plan_groupe(D, SA, A, K, marge=0.10, pieds=0.88, duree=54, label='PG Sasaki montre Erzo')
        n = kit.replique(D, 'sasaki', "Quand Erzo l'a frappé, son scanner a dit « aucune donnée ».", dur=T(98))
        sfx('combat/pas/pieds_traines_03', 0.4, at=SA)
        yield 54
        K.pose('serieux_3_4')
        souvenir(K, 'AUCUNE DONNÉE', 36, msg_y=0.80)
        yield 36
        # retour au présent : Sasaki se tourne vers Hanane
        SA.face = -1; SA.pose('pointe_choc')
        gp(SA, taille=1.15, duree=n - 90 + 26)
        sfx('combat/pas/pieds_traines_02', 0.35, at=SA)
        yield n - 90
        n = kit.replique(D, 'sasaki', 'Et les cages ont pas marché sur vous deux !', dur=T(77))
        yield 26
        HN.pose('neutre_poings_sur_hanches')
        souvenir(HN, 'CIBLE INTROUVABLE', 18, lock=False, size=86)
        yield 18
        souvenir(K, 'CIBLE INTROUVABLE', 18, lock=False, size=86)
        yield 18
        HN.pose('regard_en_coin')                                     # elle ne dit rien : un regard en coin (réaction muette)
        gp(HN, taille=1.15, duree=n - 62 + 14)
        yield n - 62 + 14
        # Luna
        L.face = 1; L.pose('index_leve')
        gp(L, taille=1.15, duree=50)
        n = kit.replique(D, 'luna', '« Négligeable »… il vous a même pas regardés.', dur=T(80))
        yield 50
        K.pose('serieux_3_4')
        tgp(K, taille=1.6, duree=n - 50)
        yield 24
        K.pose('de_face_determine')                                   # il comprend : un demi-sourire
        sfx('combat/pas/pieds_traines_04', 0.35, at=K)
        yield n - 74

        # ============================================================ B. le plan (Hanane le mène)
        HN.pose('pointe_du_doigt')
        n = T(83) + P
        gp(HN, taille=1.15, duree=n - 26, pousse=1.04)
        kit.replique(D, 'hanane', "Erzo et moi, on monte sur le toit. On l'occupe.", dur=T(83))
        yield n - 26
        # le toit de la tour, là-haut (le cadran décompte) : la fin de la phrase et la respiration
        HN.pose('neutre_poings_sur_hanches')
        cut('gros', 'INSERT le toit de la tour (cadran)', 0.0, cadran_cy(22.0, 520.0), 22.0, hc=520, duree=26, pousse=1.05, dof=0.6)
        sfx('ambiance/interieur/horloge_tic_tac_01', 0.32, dur=0.9, fo=0.3)
        yield 26
        # Ashura, Luna, Sasaki
        L.face = 1; L.pose('neutre_bras_croises')
        A.face = -1; A.pose('determine_face')
        SA.face = -1; SA.pose('gene_mains_jointes')
        kit.plan_groupe(D, L, SA, A, marge=0.14, pieds=0.86, duree=54, pousse=1.025, label='PG Luna, Sasaki, Ashura')
        n = kit.replique(D, 'hanane', 'Ashura, Luna : vous emmenez Sasaki dans la tour.', dur=T(84))
        yield 54
        tgp(SA, taille=1.55, duree=n - 54)
        yield 18
        SA.pose('motive_poing_leve')                                  # il se donne du courage (accent de la musique)
        sfx('combat/whoosh/whoosh_vetement_02', 0.5, at=SA)
        yield n - 72
        # Evan
        E.pose('quoi_de_face')
        gp(E, taille=1.2, duree=T(40) + P)
        yield kit.replique(D, 'evan', 'Et moi ?', dur=T(40))
        E.pose('neutre_profil_droite')
        kit.champ(D, HN, E, taille=0.95, duree=38, label='CH Hanane / Evan')
        n = kit.replique(D, 'hanane', 'Toi, il te lit. Tu frappes pas.', dur=T(63))
        yield 38
        gp(HN, taille=1.3, duree=n - 38, pousse=1.04)                   # « Tu frappes pas. » : on resserre
        yield n - 38
        kit.contrechamp(D, E, HN, taille=0.95, duree=50, label='CCH Evan écoute')
        d = T(84)
        kit.replique(D, 'hanane', "Tu cours, et tu l'empêches de regarder le puits.", dur=d)
        yield 50
        E.pose('parle_bouche_fermee')
        tgp(E, taille=1.6, duree=d - 50 + P + 6, pousse=1.05)
        yield d - 50
        sfx('ambiance/coeur/battement_coeur_unique_01', 0.55)          # silence : il encaisse
        yield P + 6
        kit.contrechamp(D, E, HN, taille=1.05, duree=36, label='CCH Evan accepte')
        n = kit.replique(D, 'evan', '…Ok. Cette fois, je suis.', acteur=E, geste='hoche_la_tete_oui', fps=9, apres='neutre_profil_droite', dur=T(56))
        yield 36
        HN.pose('yeux_fermes')                                        # elle ferme les yeux : la concentration commence
        gp(HN, taille=1.15, duree=n - 36 + 6, pousse=1.03)
        yield n - 36 + 6
        if D.f != F_POS: kit.avertir(D, f's16 : fin des dialogues à l\'image {D.f}, F_POS = {F_POS} (à recaler)')
        yield until(F_POS)

        # ============================================================ C. le réveil
        # on a reculé : Erzo et Hanane s'avancent au centre, les autres en retrait (au fond)
        for a, x, d, f, p in ((E, -138.0, 44.0, 1, 'neutre_profil_droite'), (L, -100.0, 52.0, 1, 'neutre_bras_croises'),
                              (SA, 100.0, 52.0, -1, 'neutre_profil'), (A, 138.0, 44.0, -1, 'bras_croises')):
            a.x = a.px = x; a.d = d; a.face = f; a.pose(p)
        HN.x = HN.px = -78.0; HN.face = 1; HN.play('marche', fps=12)
        K.x = K.px = 80.0; K.face = -1; K.play('marche', fps=12)
        show(*GROUPE)
        z = 4.2
        cut('large', 'PL Erzo et Hanane s\'avancent au centre', 0.0, cam.cyg(z) + 18, z, hc=34, duree=30, pousse=1.04)
        kit.maintenant(D, D.move(HN, x=-30.0, dur=26, e='out')); kit.maintenant(D, D.move(K, x=30.0, dur=26, e='out'))
        for i in range(4):
            sfx('combat/pas/pas_gravier_0%d' % (i % 4 + 1), 0.42, at=HN if i % 2 else K, f=D.f + 2 + 6 * i, align=False)
        sfx('puissance/vent/vent_continu_03', 0.30, dur=10.0, fi=3.0, fo=1.5)
        yield 26
        HN.pose('yeux_fermes'); K.pose('pensif_yeux_fermes_poing_menton')
        yield until(F_CONC)

        # face à face, yeux fermés : le sol se met à trembler
        M['conc'] = D.f
        kit.plan_a_deux(D, HN, K, remplir=0.72, duree=30, pousse=1.03, label='P2 face à face, yeux fermés')
        base = dict(x=0.0, t_lift=40, rise=110, t_boost=F_PUNCH - F_CONC, h2=1.9, t_burst=F_BURST - F_CONC, cx_burst=0.0,
                    burst_v=2.6, burst_vy=1.3, glow=0.9, glow_t=F_PUNCH - F_CONC)
        keep(D.fx('s16_cailloux', N - D.f, 'under', w=95.0, n=26, seed=11, size=2.0, h=20.0, dv=22.0, stagger=46, **base))
        keep(D.fx('s16_cailloux', N - D.f, 'over', w=150.0, trou=62.0, n=9, seed=23, size=2.4, h=16.0, dv=10.0, v0=-14.0, stagger=40,
                  ombre=False, **base))
        sfx('puissance/grondements/grondement_sol_02', 0.35, dur=11.0, fi=2.5, fo=1.0)
        sfx('ambiance/coeur/battement_coeur_lent_01', 0.40, dur=(F_PUNCH - F_CONC) / FPS, fi=1.0, fo=1.5)
        yield 30

        # « Ça fait longtemps… »
        K.pose('ouvre_un_oeil')
        tgp(K, taille=1.6, duree=48, pousse=1.05)
        keep(D.fx('s16_aura', N - D.f, 'under', attach=K, h=40.0, w=15.0, amt=0.22, fadein=30, seed=5))
        n = kit.replique(D, 'erzo', "Ça fait longtemps que t'as pas fait ça ?", dur=T(74))
        yield 48
        kit.plan_a_deux(D, HN, K, remplir=0.64, duree=n - 48, pousse=1.04, label='P2 Erzo ouvre un œil')
        yield n - 48
        HN.pose('yeux_fermes')
        tgp(HN, taille=1.6, duree=50, pousse=1.04)
        crepite(HN, T(79) + P, k=0.7, every=6, wmax=7.0)
        sfx('puissance/electricite/gresillement_01', 0.22, at=HN, dur=(T(79) + P) / FPS, fi=0.3, fo=0.4)
        n = kit.replique(D, 'hanane', "Ça fait longtemps que j'ai pas eu de raison.", dur=T(79))
        yield 50
        # au ras du sol : les cailloux montent entre leurs pieds, le sol se fend
        cut('gros', 'INSERT au ras du sol : cailloux en lévitation, fissures', 0.0, 7.0, 26.0, hc=2.0, duree=n - 50, pousse=1.05)
        keep(D.fx('s16_fissures', N - D.f, 'under', x=0.0, n=8, L=46.0, grow=60, heat=0.45, seed=4, fadeout=20))
        sfx('combat/sol/sol_craque_02', 0.55, f=D.f + 6); sfx('combat/sol/sol_craque_05', 0.5, f=D.f + 24)
        sfx('puissance/debris/retombee_pierres_02', 0.4, f=D.f + 14)
        yield n - 50
        yield 1
        # ils ouvrent les yeux
        K.pose('serieux_3_4')
        tgp(K, taille=1.75, tete=0.08, duree=12, pousse=1.06)
        sfx('puissance/charge/montee_puissance_08', 0.55, dur=1.4, fo=0.3)
        tremble(K, 12, 0.6)
        yield until(F_PUNCH - 7)

        # LES DEUX POINGS DANS LE SOL (lourd : anticipation, coupe x2, arrêt, secousse, fissures, cailloux qui bondissent)
        K.pose('arme_le_poing')
        z = 11.0
        cut('moyen', 'PM Erzo arme les poings', K.x - 8.0, cam.cyg(z) + 9.0, z, hc=14.0, duree=7, pousse=1.10)
        tremble(K, 7, 1.0)
        sfx('combat/whoosh/whoosh_lourd_03', 0.75, at=K, f=F_PUNCH, align=True)
        sfx('voix/combat_hommes/cri_attaque_homme_04', 0.55, at=K, f=F_PUNCH - 3, align=False)
        yield until(F_PUNCH)
        M['punch'] = D.f
        K.pose('r11_21')
        fx_, fy_ = K.x - 9.0, 1.0
        z = 22.0
        cut('gros', 'TGP les poings dans le sol (coupe x2)', fx_ + 2.0, 13.0, z, hc=4.0, duree=8, pousse=1.06)
        kit.impact(D, K, 'sol', 3, note='les deux poings d\'Erzo dans le sol : fissures, cailloux en lévitation')
        D.fx('flash', 5, 'screen', color=(70, 160, 255), alpha=0.35, curve='out', add=True)
        cam.shake(60, 8)
        D.fx('hit', 5, 'over', x=fx_, y=fy_ + 2.0, r=11.0, scheme='fire', ang=-90, n=10, streaks=8)
        D.fx('ring', 14, 'under', x=fx_, y=0.5, r0=4.0, r1=130.0, flat=0.22, color=(90, 190, 255), width=5.0, alpha=0.9)
        D.fx('debris', 26, 'over', x=fx_, y=1.0, n=22, speed=1.2, ang=90, spread=80, pal='rock', size=0.35, g=0.05)
        keep(D.fx('s16_fissures', N - D.f, 'under', x=fx_, n=10, L=110.0, grow=6, heat=1.0, seed=9, fadeout=40))
        for k_, dx_ in enumerate((-34, -12, 10, 30, -58, 52)):
            D.decal('crack', fx_ + dx_, 3 + (k_ % 3) * 5, 22)
        D.decal('crater', fx_, 2, 14)
        keep(D.fx('s16_aura', N - D.f, 'under', attach=K, h=44.0, w=17.0, amt=1.0, fadein=3, seed=6))
        keep(D.fx('s02_force', N - D.f, 'under', attach=K, off=(0.0, 18.0), r=26.0, amt=0.55, rings=2))
        S.rim(K, **RIM_FORCE)
        sfx('combat/chutes/impact_sol_lourd_07', 1.0, at=K, coup=4)
        sfx('combat/sol/impact_pierre_02', 0.9, at=K, coup=4)
        sfx('puissance/explosions/explosion_moyenne_09', 0.75, coup=4)
        sfx('combat/sol/sol_craque_01', 0.8, at=K)
        sfx('puissance/debris/eboulis_gravats_01', 0.55, at=K)
        sfx('puissance/grondements/tremblement_01', 0.55, start=1.0, dur=4.0, fi=0.02, fo=1.6, align=False)
        sfx('puissance/vent/rafale_04', 0.55, dur=4.0, fi=0.05, fo=1.5)
        sfx('puissance/charge/aura_02', 0.5, dur=8.0, fi=0.2, fo=1.5)
        yield 8                                                        # arrêt : l'image vit (secousse, fissures, éclats)
        # plan large : l'aura orange l'enveloppe, les cailloux bondissent et flottent, le vent souffle, les autres se protègent
        L.pose('mains_devant_visage'); SA.pose('se_protege_peur'); A.pose('surprise'); E.pose('bloque_bras_en_x')
        z = 4.6
        cut('large', 'PL l\'aura d\'Erzo, les cailloux en lévitation', 0.0, cam.cyg(z) + 16, z, hc=16, duree=30, pousse=1.05)
        for sgn in (-1, 1):
            for j in range(3):
                D.fx('puff', 22, 'under', delay=j * 3, x=K.x + sgn * (14 + 12 * j), y=0, kind='dust_m', scale=0.6, vx=sgn * 2.2,
                     flip=sgn < 0, alpha=0.7)
        D.fx('lines_d', 26, 'over', ang=0, n=26, speed=60, len=180, thick=2, alpha=0.30, color=(235, 225, 245), fadein=3, fadeout=8)
        keep(D.fx('motes', F_BURST + 60 - D.f, 'over', n=40, kind='dust', wind=(16.0, -1.5), cols=[hexc('#e8d8f0'), hexc('#c0b0d0')],
                  size=0.9, alpha=0.5, fadein=6, fadeout=20))
        crepite(HN, 30, k=0.9, every=3, wmax=6.0)
        tremble(HN, 30, 0.5)
        yield until(F_SAUT - 16)

        # HANANE : elle se ramasse, l'électricité monte, elle bondit -> flash blanc -> réapparaît crépitante
        HN.pose('genoux_flechis')
        gp(HN, taille=1.25, tete=0.14, duree=16, pousse=1.05)
        crepite(HN, 16, k=1.1, every=2, wmax=9.0)
        keep(D.fx('s16_halo', 16, 'under', attach=HN, off=(0.0, 16.0), r=22.0, color=(90, 255, 110), gain=0.35, fadein=8))
        sfx('puissance/electricite/arc_electrique_02', 0.6, at=HN)
        sfx('puissance/electricite/bourdonnement_ht_04', 0.4, at=HN, dur=1.6, fi=0.2, fo=0.3)
        tremble(HN, 16, 0.7)
        yield until(F_SAUT)
        HN.play('transformation_puissance', fps=3.75, loop='once')
        kit.maintenant(D, D.move(HN, y=10.0, dur=8, e='out'))
        sfx('combat/whoosh/whoosh_moyen_08', 0.6, at=HN)
        sfx('voix/combat_femmes/cri_guerriere_02', 0.55, at=HN, f=F_FLASH - 2, align=False)
        crepite(HN, 8, k=1.2, every=2, wmax=9.0)
        yield until(F_FLASH)
        M['flash'] = D.f
        D.fx('flash', 2, 'screen', color=(255, 255, 255), alpha=1.0, curve='hold')       # LA seule image blanche (2 images)
        sfx('puissance/teleportation/disparition_pop_02', 0.7, at=HN)
        sfx('puissance/foudre/tonnerre_court_01', 0.8, dur=3.5, fo=1.5)
        sfx('puissance/electricite/decharge_tesla_01', 0.9, at=HN, coup=3)
        D.fx('ring', 12, 'over', x=HN.x, y=HN.y + 16.0, r0=6.0, r1=60.0, flat=1.0, color=(200, 255, 190), width=4.0, alpha=0.9)
        yield until(F_REAPP)

        # ILS SE LÈVENT ENSEMBLE : écran partagé (Hanane à gauche, en l'air ; Erzo à droite, qui se relève)
        M['reapp'] = D.f
        HN.pose('cri_de_puissance'); HN.y = 12.0
        S.rim(HN, **RIM_ECLAIR)
        K.play(['r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=9, loop='once')
        Lc = D.panel(cx=HN.x, z=13.0); Rc = D.panel(cx=K.x, z=13.0)
        Lc.cut(cx=HN.x + 4.0, cy=HN.y + 18.0, z=13.0, hc=10.0, auto_hc=False); Lc.to(32, 'lin', zmul=1.08)
        Rc.cut(cx=K.x - 3.0, cy=Rc.cyg(13.0) + 6.0, z=13.0, hc=10.0, auto_hc=False); Rc.to(32, 'lin', zmul=1.08)
        D.split_diag(Lc, Rc, ang=7, show=[[HN], [K]])
        D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan='partage',
                                          label='ÉCRAN PARTAGÉ : ils se lèvent ensemble', z=13.0))
        D.go(D.split_set(30, push=0.35))
        crepite(HN, 34, k=1.5, every=1, wmax=11.0)
        keep(D.fx('s16_halo', N - D.f, 'under', attach=HN, off=(0.0, 16.0), r=26.0, color=(90, 255, 110), gain=0.5, puls=0.25))
        D.fx('ring', 16, 'over', attach=HN, off=(0.0, 16.0), r0=8.0, r1=90.0, flat=1.0, color=(140, 255, 150), width=5.0, alpha=0.85)
        D.fx('ring', 16, 'under', attach=K, r0=6.0, r1=120.0, flat=0.22, color=(90, 190, 255), width=5.0, alpha=0.85)
        Lc.shake(30, 8); Rc.shake(30, 8)
        sfx('puissance/teleportation/apparition_claque_01', 0.85, at=HN)
        sfx('puissance/electricite/court_circuit_03', 0.6, at=HN)
        sfx('puissance/electricite/arc_continu_01', 0.35, at=HN, dur=4.5, fi=0.05, fo=1.0)
        sfx('puissance/charge/montee_puissance_10', 0.6, at=K, dur=2.2, fo=0.4)
        sfx('voix/combat_hommes/cri_attaque_homme_02', 0.55, at=K, f=D.f + 6, align=False)
        sfx('combat/sol/debris_rocher_04', 0.6, at=K, f=D.f + 4)
        yield until(F_HERO)

        # plan héroïque, contre-plongée : Hanane se pose, Erzo de face, l'aura et les éclairs
        D.split_off()
        HN.pose('de_face_poings_sur_hanches'); HN.y = 9.0
        K.pose('colere_garde_face')
        z = 8.0
        cut('moyen', 'PM héroïque : Hanane et Erzo côte à côte', 0.0, cam.cyg(z) + 12, z, hc=6.0, duree=18, pousse=1.04)
        kit.maintenant(D, D.move(HN, y=0.0, dur=8, e='in'))
        crepite(HN, 18, k=1.2, every=2, wmax=9.0)
        sfx('combat/pas/atterrissage_terre_01', 0.7, at=HN, f=D.f + 8)
        D.fx('puff', 14, 'under', delay=8, x=HN.x, y=0, kind='dust_m', scale=1.0)
        yield until(F_CLASH - 8)

        # LES POINGS ENTRECHOQUÉS (lourd : anticipation 8 im., la caméra pousse, arrêt 7 im., secousse, onde, halo)
        K.play('poings_entrechoques', fps=7.5, loop='once')
        tgp(K, taille=1.45, tete=0.12, duree=8, pousse=1.12)
        tremble(K, 8, 0.8)
        sfx('combat/whoosh/whoosh_lourd_07', 0.7, at=K, f=F_CLASH, align=True)
        yield until(F_CLASH)
        M['clash'] = D.f
        K.pose('r0_11')
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        cxp, cyp = K.x + K.face * (lr - 6.0), K.y + lh
        kit.impact(D, K, 'poings', 4, note='Erzo entrechoque ses poings : onde de choc, tous les cailloux soufflés')
        cam.punch(0.25, 0.8); cam.shake(60, 9)
        D.fx('hit', 6, 'over', x=cxp, y=cyp, r=5.0, scheme='white', ang=90, n=12, streaks=8)
        D.fx('s16_halo', 9, 'under', x=K.x, y=K.y + 18.0, r=34.0, color=(40, 140, 255), gain=0.55, fadeout=6)
        D.fx('ring', 12, 'over', x=cxp, y=cyp, r0=3.0, r1=44.0, flat=1.0, color=(220, 240, 255), width=4.0, alpha=0.7)
        D.fx('sparks', 14, 'over', x=cxp, y=cyp, n=26, speed=2.6, ang=90, spread=160, scheme='fire')
        D.fx('lines_r', 8, 'screen', sx=W / 2, sy=H / 2, n=60, inner=0.40, alpha=0.4, fadeout=5)
        D.chroma(8, 6)
        sfx('combat/coups/coup_poing_tres_lourd_02', 1.0, at=K, coup=4)
        sfx('puissance/explosions/explosion_enorme_02', 0.8, coup=4)
        sfx('combat/sol/impact_pierre_04', 0.7, coup=4)
        sfx('puissance/vent/souffle_puissant_05', 0.8)
        sfx('puissance/grondements/passage_puissant_01', 0.5, start=0.5, dur=3.0, fi=0.02, fo=1.2, align=False)
        yield 7                                                        # arrêt sur l'image du choc (l'image vit)
        K.play(['r0_12', 'r0_13'], fps=10, loop='once')
        yield until(F_BURST)

        # plan large : l'onde souffle tous les cailloux, mur de poussière, les autres plient sous le souffle
        z = 4.4
        cut('large', 'PL l\'onde souffle les cailloux, mur de poussière', 0.0, cam.cyg(z) + 18, z, hc=18, duree=25, pousse=0.97)
        D.fx('ring', 18, 'under', x=0.0, y=0.5, r0=10.0, r1=320.0, flat=0.2, color=(200, 220, 255), width=6.0, alpha=0.8)
        for sgn in (-1, 1):
            for j in range(5):
                D.fx('puff', 26, 'under', delay=j * 2, x=sgn * (50 + 30 * j), y=0, kind='dust_m', scale=0.7, vx=sgn * 3.0,
                     flip=sgn < 0, alpha=0.75)
        D.fx('lines_d', 22, 'over', ang=0, n=34, speed=90, len=260, thick=3, alpha=0.35, color=(235, 225, 245), fadeout=8)
        cam.shake(30, 10)
        for a in (L, SA, A, E): a.jit = 1.2
        tremble(L, 14, 0.9); tremble(SA, 14, 0.9)
        sfx('puissance/vent/rafale_06', 0.6, dur=3.0, fi=0.02, fo=1.2)
        sfx('puissance/debris/retombee_debris_03', 0.6, f=D.f + 14)
        sfx('puissance/debris/retombee_pierres_01', 0.5, f=D.f + 20)
        sfx('combat/sol/debris_pierres_06', 0.55, f=D.f + 9)
        yield 25

        # Evan, soufflé, qui sourit
        E.d = 0.0; E.pose('sourire_malicieux'); E.face = 1
        gp(E, taille=1.2, duree=T(56) + P, pousse=1.03)
        yield kit.replique(D, 'evan', '…Vous êtes des monstres.', dur=T(56))
        # le rire de victoire
        K.play('tete_renversee_yeux_fermes', fps=8, loop='once')
        HN.face = 1; HN.play('victoire', fps=5, loop='once')
        kit.plan_a_deux(D, HN, K, remplir=0.66, duree=38, pousse=1.03, label='P2 le rire de victoire')
        sfx('voix/generique/rire_homme_01', 0.55, at=K, f=D.f + 10, align=False)
        sfx('voix/generique/petit_rire_femme_01', 0.5, at=HN, f=D.f + 14, align=False)
        crepite(HN, 38, k=0.9, every=4, wmax=8.0)
        yield 38

        # de dos, face à la tour (le cadran décompte), puis ils partent
        HN.pose('de_dos'); K.pose('de_dos_debout')
        EB.x = EB.px = 0.0; EB.d = 30.0; EB.face = 1; EB.pose('de_dos')
        HN.x = HN.px = -28.0; K.x = K.px = 28.0
        show(HN, K, EB)
        z = 4.0
        cut('large', 'PL de dos face à la tour', 0.0, cam.cyg(z) + 52, z, hc=80, duree=72, pousse=1.06)
        crepite(HN, 34, k=1.0, every=3, wmax=6.0)
        sfx('puissance/vent/vent_continu_05', 0.3, dur=2.0, fi=0.3, fo=0.8)
        yield 32
        # Hanane file dans un éclair vert ; Erzo court vers la tour ; Evan le suit
        M['depart'] = D.f
        D.fx('s16_arc', 6, 'over', x=HN.x, y=16.0, x2=HN.x + 8.0, y2=420.0, n=3, scheme='green', wmax=9.0)
        D.fx('flash', 3, 'screen', color=(120, 255, 140), alpha=0.25, curve='out', add=True)
        HN.visible = False
        sfx('puissance/teleportation/teleport_envol_01', 0.8, at=HN)
        sfx('puissance/electricite/arc_electrique_01', 0.6, at=HN)
        K.play('court_de_dos', fps=14)
        sfx('combat/whoosh/dash_rapide_01', 0.6, at=K)

        def part(a, n, d1, delay=0):
            def g():
                if delay: yield delay
                d0 = a.d
                for i in range(n):
                    a.d = d0 + (d1 - d0) * ((i + 1) / n) ** 1.3
                    if i % 4 == 0: D.fx('puff', 12, 'under', x=a.x, y=0, d=a.d, kind='dust_s', scale=0.8)
                    yield 1
                a.visible = False
            return kit.maintenant(D, g())
        part(K, 36, 420.0)
        EB.play('court_vers_le_fond', fps=14)
        part(EB, 38, 420.0, delay=6)
        for i in range(6):
            sfx('combat/pas/course_0%d' % (i % 6 + 1), 0.35, at=K, f=D.f + 3 + 5 * i, align=False)
        yield 40
        # le cadran : 07:11… (la scène 17 démarre à 07:10)
        cut('gros', 'INSERT cadran : 07:11', 0.0, cadran_cy(18.0, 520.0), 18.0, hc=520, duree=until(N), pousse=1.12, dof=0.6)
        sfx('ambiance/interieur/horloge_tic_tac_01', 0.4, dur=until(N) / FPS, fo=0.3)
        sfx('puissance/grondements/grondement_fond_01', 0.35, dur=until(N) / FPS, fi=0.3, fo=0.6)
        yield until(N)

    D.run(main())

    # ------------------------------------------------------------------ musique : le grand coup grave sur les poings entrechoqués
    f_clash = M['clash']
    ofs = ACCENT - f_clash / FPS
    t = lambda f: round(f / FPS, 3)
    perc = [(0.0, 0.55), (t(M['conc']) - 1.0, 0.55), (t(M['conc']), 0.10), (t(M['punch']) - 0.4, 0.18), (t(M['punch']), 0.7),
            (t(M['reapp']), 0.85), (t(f_clash) - 0.1, 1.0), (50.0, 1.0)]
    mus = musique_s16(ofs, N / FPS, perc)
    kit.musique(D, mus, debut_s=0.0, db=-1.0, fondu_in=0.6, fondu_out=0.8,
                cles=[(0, 0), (M['conc'] - 15, 0), (M['conc'] + 10, -4), (M['punch'] - 10, -3), (M['punch'], 0), (f_clash, 1.0),
                      (N, 0)],
                credit=f'{CREDIT} (extrait depuis {ofs:.2f} s ; percussions remixées)')
    D.kit['tl']['compte_a_rebours'] = dict(depart='07:55', image0=DEPART, fin=f'{sec_a(N - 1) // 60:02d}:{sec_a(N - 1) % 60:02d}',
                                          note=f'la scène 17 démarre à 07:10 (image N = {N / FPS:.1f} s ; 45 s de compte à rebours étirés sur la scène)')
    D.kit['tl']['musique_calage'] = dict(fichier=MUS, depuis_s=round(ofs, 3), accent_s=ACCENT, image_accent=f_clash, percussions=perc)
    D.kit['tl']['reveil'] = {k: v for k, v in M.items()}
    return D


def credits_musique():
    p = os.path.join(kit.OUT_FILM, NOM + '_credits.txt')
    if not os.path.exists(p): return
    txt = open(p, encoding='utf-8').read()
    if 'MUSIQUES (détail)' in txt: return
    txt += ('\nMUSIQUES (détail)\n'
            '  « Heroic Demise [Updated Version] » — Matthew Pablo (www.matthewpablo.com), OpenGameArt — CC-BY 3.0\n'
            '    https://opengameart.org/content/heroic-demise-updated-version — https://creativecommons.org/licenses/by/3.0/\n'
            '    modifications : extrait, percussions séparées (HPSS) et dosées pour qu\'elles reviennent pendant le réveil,\n'
            '    niveau, baissé sous les voix\n')
    open(p, 'w', encoding='utf-8').write(txt)


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 0), titre='Scène 16 — Illisibles')
    credits_musique()
