"""SCÈNE 15 « Ceux qui restent » (story/structure.md §4) — fiche 65 s, ~78 s depuis que les dialogues sont posés
(consigne « rapide pour les combats, PAS rapide pour les dialogues ») ; compte à rebours 09:00 -> 07:55 étiré sur toute la scène.
Les ruines de la cour (engine/decor_tour.py, vue « ruines », ciel violet fissuré lumineux) ; au fond, le cadran de la tour
décompte en blanc (calculé à partir du numéro d'image). Tristesse -> espoir.

  1  ouverture : la cour en ruines, le cadran 09:00 ; le groupe éparpillé dans les débris (les notifications grises
     « … a essayé de rejoindre le serveur — invitations désactivées » arrivent déjà, une à la fois, dans le coin)
  2  le deuil : Evan (« J'avais promis… / Je l'ai donné en trente secondes. »), Luna en larmes (très gros plan), Ashura et
     sa paume vide (l'étincelle de chaos qui meurt), Sasaki (« C'est de ma faute. »)
  3  Hanane se lève et relève Evan : champ-contrechamp qui se resserre sur elle (jamais plus de deux répliques d'affilée
     sur elle), contrechamp sur Sasaki, Ashura, Luna ; « Sasaki serait dans la corbeille » ; Sasaki comprend
  4  les notifications s'empilent ; chacun lève la tête ; Evan se relève ; tout le monde regarde la tour (de dos), cadran
  5  la vanne (après l'espoir) : Erzo s'assoit à côté d'Ashura, « Bienvenue chez les membres. » / « …Ta gueule. »
Musique : « Sad orchestral theme » (Gichco, CC0) qui laisse place à « Heroic Minority » (Alexandr Zhelanov, CC-BY 3.0),
fondu enchaîné préparé dans work/s15/ (un seul fichier pour le kit).

  python3 -I scenes/s15_ceux_qui_restent.py          -> out/film/s15.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s15_ceux_qui_restent.py build    construction + timeline + crédits
  python3 -I scenes/s15_ceux_qui_restent.py png [f…] images de contrôle + planche-contact
"""
import os, sys, math, json, hashlib, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import kit, decor_tour as dt, decor_ecole as de, s15_restent as R15
from engine.director import FPS
from engine.gfx import W, H, ease

kit.TEMPO_DIALOGUE = 1.3 ; kit.PAUSE_DIALOGUE = 15     # dialogues posés : respiration de 0,5 s après chaque réplique

NOM = 's15'
N = 2342                              # ~78 s (dialogues posés) ; le compte à rebours descend de 65 s : 09:00 -> 07:55
DEPART = 540                          # secondes au compte à rebours à l'image 0 (09:00)
CR_S = 65                             # secondes décomptées sur la scène (la scène 16 démarre à 07:55, image N)
MUS_A = 'assets/music/libres/06_tristesse_perte/sad_orchestral_theme.flac'
MUS_B = 'assets/music/libres/08_espoir_remontee/heroic_minority.mp3'
CREDIT_A = '« Sad orchestral theme » par Gichco (obscure music, OpenGameArt, CC0) — https://opengameart.org/content/sad-orchestral-theme'
CREDIT_B = ('« Heroic Minority » par Alexandr Zhelanov (https://soundcloud.com/alexandr-zhelanov) — CC-BY 3.0, OpenGameArt — '
            'https://opengameart.org/content/heroic-minority')
WORK = os.path.join(ROOT, 'work', 's15')

# places (x monde) : Hanane à gauche face au groupe ; Evan affaissé devant elle ; Luna, Sasaki, Ashura (les trois qui étaient
# en cage) ensemble ; Erzo un peu à l'écart à droite
X = dict(hanane=-150.0, evan=-78.0, luna=-4.0, sasaki=58.0, ashura=122.0, erzo=205.0)
RIM = dict(color='#efd2ff', amt=0.5, light=(-0.35, 1.0), width=1, halo=0.12, keep_outline=True)
# étalonnage : celui du kit (crépuscule de l'essai) un peu moins saturé : le ciel est déjà violet (jamais un violet saturé)
GRADE_BG = dict(kit.GRADE_BG); GRADE_BG['sat'] = 0.98; GRADE_BG['mul'] = (0.72, 0.75, 0.75)


def sec_a(f):
    """secondes affichées par le compte à rebours à l'image f : 09:00 à l'image 0, 07:55 à l'image N (horloge étirée sur la
    scène depuis que les dialogues sont posés, comme la scène 16)"""
    return max(0, int(math.ceil(DEPART - f * CR_S / N - 1e-6)))


def musique_s15(t_fondu, ofs_b, dur_s, xf=3.0):
    """fondu enchaîné A (dès 0 s) -> B (à partir de ofs_b s) centré sur t_fondu s ; écrit work/s15/musique_<empreinte>.wav"""
    import soundfile as sf
    key = hashlib.md5(json.dumps([t_fondu, ofs_b, dur_s, xf, 2]).encode()).hexdigest()[:10]
    out = os.path.join(WORK, f'musique_{key}.wav')
    if os.path.exists(out): return os.path.relpath(out, ROOT)
    os.makedirs(WORK, exist_ok=True)
    a, sr = sf.read(os.path.join(ROOT, kit._musique_48k(MUS_A)), dtype='float32')
    b, _ = sf.read(os.path.join(ROOT, kit._musique_48k(MUS_B)), dtype='float32')
    n = int(round((dur_s + 2.0) * sr))
    y = np.zeros((n, 2), np.float32)
    t = np.arange(n) / sr
    u = np.clip((t - (t_fondu - xf / 2)) / xf, 0, 1)
    ga, gb = np.cos(u * np.pi / 2), np.sin(u * np.pi / 2)            # fondu à puissance constante
    na = min(n, len(a)); y[:na] += a[:na] * ga[:na, None]
    i0 = int(round((t_fondu - xf / 2) * sr)); j0 = int(round((ofs_b - xf / 2) * sr))
    if j0 < 0: i0 -= j0; j0 = 0
    m = min(n - i0, len(b) - j0)
    y[i0:i0 + m] += b[j0:j0 + m] * gb[i0:i0 + m, None] * 1.12      # B un peu plus fort que A (A est très doux)
    sf.write(out, y, sr, subtype='FLOAT')
    return os.path.relpath(out, ROOT)


def build():
    D, S = kit.scene(images=N, vue=dt.bg('ruines', 'violet', compte=DEPART))
    cam = D.cam
    st = dict(sec=None, notifs=[], i_pnj=0, tl_notifs=[])

    def fond():
        """le décor (ruines, ciel violet fissuré) avec le compte à rebours de CETTE image sur le cadran de la tour"""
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

    HN = acteur('hanane', X['hanane'], 1, 'accroupie')
    E = acteur('evan_alt', X['evan'], -1, 'abattu')
    EB = acteur('evan', X['evan'], 1, 'de_dos', False)           # Evan de dos (même pose que dans tout le film, planche principale)
    L = acteur('luna', X['luna'], -1, 'assise_yeux_fermes')
    LT = acteur('luna', X['luna'], 1, 'tete_face_pleure', False)  # très gros plan : la tête seule (cadre coupé au cou)
    SA = acteur('sasaki', X['sasaki'], -1, 'honteux_tete_basse')
    A = acteur('ashura', X['ashura'], -1, 'yeux_fermes_tete_basse')
    K = acteur('erzo', X['erzo'], -1, 'assis_epuise')
    TOUS = [HN, E, EB, L, LT, SA, A, K]
    GROUPE = [HN, E, L, SA, A, K]

    def show(*acts):
        for a in TOUS: a.visible = a in acts

    sfx = lambda nom, vol=1.0, **k: kit.sfx(D, nom, vol, **k)

    # ------------------------------------------------------------------ tâches de fond
    def horloge():
        """le cadran suit le compte à rebours ; une seconde = un nouveau décor (le dessin est en cache, seul le cadran change)"""
        while True:
            if sec_a(D.f) != st['sec']:
                old = D.bg
                fond()
                for k in ('dof', 'blur_x', 'dim'):
                    if k in old: D.bg[k] = old[k]
            yield 1
    D.go(horloge(), 'fx')

    def poussiere():
        """cendres et poussière qui flottent dans l'air (jamais une image morte)"""
        D.fx('motes', N, 'over', n=26, kind='dust', wind=0.25, cols=('#d8c8e8', '#a898c0', '#f0e0f0'), size=1.0, alpha=0.45,
             fadein=10, fadeout=10)
        yield 1
    kit.maintenant(D, poussiere())

    def notif(texte='a essayé de rejoindre le serveur', dur=110, vol=0.32, snd='tech/notifications/pop_instrument_01', nmax=3.2):
        """notification grise en haut à droite : les anciennes descendent d'une place"""
        for e in st['notifs']:
            if e['t0'] + e['dur'] > D.f:
                sl = e['p']['slot'] + 1
                e['p']['slot'] = sl; e['p']['moves'] = e['p']['moves'] + [(D.f, sl)]
        nom, col = R15.PNJ[st['i_pnj'] % len(R15.PNJ)]; st['i_pnj'] += 1
        e = D.ui('s15_notif', dur, nom=nom, col=col, texte=texte, sous='invitations désactivées', f0=D.f, moves=[(D.f, 0)],
                 slot=0, nmax=nmax)
        e['keep'] = True
        st['notifs'].append(e)
        st['tl_notifs'].append(dict(image=D.f, nom=nom))
        if snd: sfx(snd, vol)
        return e

    etat_cad = {}

    def regle(dof=None):
        """netteté du décor pour ce plan : dof petit = fond net (le cadran de la tour se lit) ; None = flou de profondeur normal"""
        D.bg = dict(D.bg)
        if dof is None: D.bg.pop('dof', None)
        else: D.bg['dof'] = float(dof)
        if etat_cad.get('e') is not None:                 # le cadran net redessiné (le décor le floute trop)
            D.stop_fx(etat_cad['e']); etat_cad['e'] = None
        if dof is not None:
            etat_cad['e'] = D.fx('s15_cadran', N + 10 - D.f, 'under', f0=D.f, depart=DEPART, dof=float(dof), pas=CR_S / N)

    def cut(plan, label, cx, cy, z, hc=30.0, duree=None, douce=True, pousse=1.03, dof=None):
        kit._annule_triche(D)
        r = kit._coupe(D, plan, label, cx, cy, z, hc, duree, douce, pousse)
        D.kit['cadre'] = None
        regle(dof)
        return r

    def cadran(label, z=16.0, duree=40, pousse=1.05):
        """INSERT sur le cadran de la tour (le compte à rebours au centre de l'image, net)"""
        hc = 300.0

        def Y(cy):
            P = de.Proj(dict(cx=0.0, cy=cy, z=z, roll=0.0, hc=hc), 'ruines', 1.0, W, H, 0.0, 0.0)
            return P.pt(0.0, de.TOUR['hor_y'], de.TOUR['d'])[1]
        y0, y1 = Y(0.0), Y(100.0)
        cut('gros', label, 0.0, (H * 0.5 - y0) * 100.0 / (y1 - y0), z, hc=hc, duree=duree, pousse=pousse, dof=0.8)

    def pm(a, haut=0.62, top=0.08, sx=None, label=None, duree=None, pousse=1.03, dof=None):
        """plan de dialogue : le perso (image affichée) en haut de l'image, à `haut` de la hauteur d'écran pour sa taille
        debout, le haut de l'image affichée à `top` ; le bas de l'image reste au décor (les sous-titres passent sur le sol,
        jamais sur un perso de la même couleur). sx = centre du perso à l'écran (défaut : de l'air devant son regard)."""
        z = haut * H / kit.hauteur_debout(a)
        x0, x1, y0, y1 = kit.bbox(a)
        if sx is None: sx = 0.40 if a.face > 0 else 0.60
        cx = (x0 + x1) / 2 - (sx - 0.5) * W / z
        cy = y1 - (0.5 - top) * H / z
        cut('moyen', label or f'PM {a.char}', cx, cy, z, hc=a.y + (y1 - a.y) * 0.8, duree=duree, pousse=pousse, dof=dof)
        bas = top + (y1 - y0) * z / H
        if bas > 0.74: kit.avertir(D, f'image {D.f} ({label or a.char}) : le perso descend à {bas:.2f} de l\'image (sous-titres)')
        return z

    def tete_luna(pose, face, sx=0.37, z=54.0, label='TGP Luna', duree=None, pousse=1.03):
        """très gros plan sur la tête seule de Luna (cadre coupé au cou)"""
        show(*[a for a in TOUS if a not in (L, EB)] )
        LT.x = L.x; LT.face = face; LT.pose(pose)
        cut('gros', label, LT.x - (sx - 0.5) * W / z, 13.2 + 0.5 * H / z, z, hc=24.0, duree=duree, pousse=pousse)

    def groupe(*acts, dof=None, **kw):
        r = kit.plan_groupe(D, *acts, **kw); regle(dof); return r

    def deux(a, b, dof=None, **kw):
        r = kit.plan_a_deux(D, a, b, **kw); regle(dof); return r

    def champ(a, b, dof=None, **kw):
        r = kit.champ(D, a, b, **kw); regle(dof); return r

    def poses(*pairs):
        for a, p in pairs: a.pose(p)

    def until(f):
        return max(0, f - D.f)

    # ------------------------------------------------------------------ la scène
    def main():
        sfx('ambiance/vent/vent_fort_village_01', 0.34, dur=N / FPS, fi=1.2, fo=1.0)
        sfx('puissance/grondements/grondement_sol_04', 0.22, dur=9.0, fi=1.5, fo=3.0)

        # ============================================================ 1. ouverture
        show(*GROUPE)
        cut('large', 'PL ruines, cadran 09:00', 10.0, 150.0, 3.0, hc=60, duree=44, pousse=1.04, dof=1.0)
        sfx('puissance/debris/retombee_pierres_01', 0.35, at=-260)
        yield 24
        sfx('ambiance/interieur/horloge_tic_tac_01', 0.30, dur=3.0, fo=0.6)
        yield 20
        cadran('INSERT cadran 08:59', z=16.0, duree=34)
        yield 34
        groupe(*GROUPE, marge=0.07, pieds=0.88, duree=50, pousse=1.025, label='PG le groupe dans les débris', dof=1.4)
        sfx('puissance/debris/retombee_debris_04', 0.3, at=X['erzo'] + 60)
        yield 14
        notif()
        yield 36

        # ============================================================ 2. le deuil
        # (dialogues posés : chaque `n` compte la réplique + la respiration kit.PAUSE_DIALOGUE)
        pm(E, haut=0.64, duree=50, pousse=1.03)
        n = kit.replique(D, 'evan', "J'avais promis que personne y toucherait.", dur=90)
        yield 50
        pm(E, haut=0.76, top=0.03, sx=0.66, label='PR evan_alt', duree=58, pousse=1.04)
        yield n - 50
        yield 3
        # Hanane l'écoute (elle connaît ce bouton), puis Sasaki baisse la tête
        pm(HN, haut=0.66, top=0.18, duree=48)
        n = kit.replique(D, 'evan', "Je l'ai donné en trente secondes.", dur=80)
        yield 48
        pm(SA, haut=0.66, top=0.12, duree=57, label='PM Sasaki baisse la tête')
        yield n - 48
        yield 10                                                         # silence voulu
        # Luna : très gros plan, la tête seule, en larmes
        tete_luna('tete_face_pleure', 1, label='TGP Luna en larmes', duree=58)
        D.kit['cadre'] = LT; D.kit['sx_parle'] = 0.37
        n = kit.replique(D, 'luna', 'Pour une fois… je trouve pas que c\'est très bien.', acteur=LT, dur=100)
        yield 58
        show(*GROUPE)
        L.pose('assise_yeux_fermes')
        pm(L, haut=0.66, top=0.24, sx=0.55, label='PM Luna assise', duree=61)
        yield n - 58
        yield 4
        # Ashura : sa main, plus de chaos
        A.pose('neutre')
        pm(A, haut=0.64, duree=46)
        n = kit.replique(D, 'ashura', 'Je sens plus rien. Plus de chaos.', dur=76)
        yield 46
        # insert sur la paume : l'étincelle rouge et noire crépite et meurt
        fr = A.sh.frame(A.gk, A.faces, A.air)
        x0, x1, y0, y1 = kit.bbox(A)
        hx = (x0 + 0.16 * (x1 - x0)) if A.face < 0 else (x1 - 0.16 * (x1 - x0))
        hy = y1 - 0.47 * (y1 - y0)
        cut('gros', 'INSERT paume d\'Ashura', hx - A.face * 5.0, hy + 4.0, 34.0, hc=hy, duree=48, pousse=1.04)
        D.fx('s15_etincelle', 40, 'over', x=hx, y=hy + 2.0, bursts=(0, 10, 19))
        notif(snd=None)
        sfx('puissance/electricite/ampoule_gresille_01', 0.4, at=A)
        yield n - 46
        yield 3
        A.pose('regard_baisse')
        # Sasaki
        pm(SA, haut=0.70, top=0.10, duree=73)
        yield kit.replique(D, 'sasaki', "C'est de ma faute.", dur=56, voix=3)
        yield 2
        # silence : Luna (la tête seule) pleure toujours
        tete_luna('tete_face_triste', 1, sx=0.5, z=50.0, label='TGP Luna silence', duree=36)
        yield 36
        show(*GROUPE)

        # ============================================================ 3. Hanane se lève
        deux(HN, E, remplir=0.55, duree=44, pousse=1.02, label='P2 Hanane se lève')
        HN.pose('accroupie')
        yield 10
        HN.pose('genoux_flechis')
        sfx('combat/pas/pas_gravier_02', 0.55, at=HN)
        yield 8
        HN.pose('neutre_poings_sur_hanches')
        sfx('combat/pas/pieds_traines_02', 0.45, at=HN)
        yield 26
        # champ sur Hanane, par-dessus l'épaule d'Evan
        champ(HN, E, taille=0.62, tete=0.10, duree=78, label='CH Hanane / Evan')
        yield kit.replique(D, 'hanane', "Tu l'as pas donné.", dur=60)
        yield 3
        # contrechamp sur ceux pour qui il a cliqué : Luna, Sasaki, Ashura lèvent la tête
        poses((L, 'assise_regard_devant'), (SA, 'neutre_profil'), (A, 'neutre'))
        groupe(L, SA, A, marge=0.16, pieds=0.86, duree=90, pousse=1.025, label='CCH Luna, Sasaki, Ashura')
        yield kit.replique(D, 'hanane', "Tu l'as échangé contre eux.", dur=72, pos='haut')
        yield 3
        # Hanane plus près (la caméra avance sur elle à chaque retour)
        pm(HN, haut=0.66, top=0.07, duree=95, pousse=1.05)
        yield kit.replique(D, 'hanane', "Le jour où j'ai créé ce serveur…", dur=80)
        # Evan l'écoute
        pm(E, haut=0.77, top=0.02, sx=0.62, label='PR Evan écoute', duree=91, pousse=1.04)
        yield kit.replique(D, 'hanane', "…j'étais toute seule dedans.", dur=74)
        yield 2
        pm(HN, haut=0.70, top=0.02, label='PR Hanane', duree=58, pousse=1.06)
        n = kit.replique(D, 'hanane', "Un serveur sans eux, c'est une salle vide.", pose='yeux_fermes', dur=100)
        yield 58
        # Luna l'écoute (la tête seule, triste)
        tete_luna('tete_profil_triste', -1, sx=0.62, label='TGP Luna écoute', duree=60)
        yield n - 58
        show(*GROUPE)
        yield 3
        # « Et si t'avais pas confirmé… » : plan à deux Hanane / Evan, puis Sasaki
        HN.pose('pointe_du_doigt')
        deux(HN, E, remplir=0.62, duree=62, pousse=1.025, label='P2 Hanane pointe Sasaki')
        n = kit.replique(D, 'hanane', "Et si t'avais pas confirmé, Sasaki serait dans la corbeille.", dur=114)
        yield 62
        SA.pose('choque')
        pm(SA, haut=0.48, top=0.03, label='PM Sasaki choqué', duree=70)
        yield n - 62
        HN.pose('neutre_poings_sur_hanches')
        yield 3
        SA.pose('hesite_main_a_la_bouche')
        pm(SA, haut=0.62, top=0.08, sx=0.58, duree=87)
        yield kit.replique(D, 'sasaki', "…Le serveur, il est à l'appli.", dur=70, voix=5)
        yield 2
        SA.pose('de_face_tete_basse_poings')
        pm(SA, haut=0.66, top=0.04, sx=0.5, label='PR Sasaki', duree=85, pousse=1.05)
        yield kit.replique(D, 'sasaki', "Et l'appli tient par moi.", dur=66, voix=4)
        yield 4

        # ============================================================ 4. les notifications ; tout le monde regarde la tour
        # elles arrivaient une à une depuis le début : maintenant elles s'empilent (en haut à droite) ; les persos sont cadrés
        # à gauche et regardent vers elles
        notif(dur=170, nmax=3.4, vol=0.42)
        L.pose('assise_regarde_en_l_air'); L.face = 1
        pm(L, haut=0.70, top=0.24, sx=0.33, label='PM Luna lit', duree=58, pousse=1.04)
        yield 14
        notif(dur=170, nmax=3.4, vol=0.42, snd='tech/notifications/clic_instrument_01')
        n = kit.replique(D, 'luna', 'Kévin… Inès… Ils essaient de revenir.', dur=84)
        yield 44
        # Evan l'entend, toujours affaissé
        E.face = 1
        pm(E, haut=0.74, top=0.06, sx=0.32, label='PR Evan entend', duree=58, pousse=1.04)
        notif(dur=170, nmax=3.4, vol=0.42)
        yield n - 44
        yield 3
        HN.pose('leve_la_tete')
        pm(HN, haut=0.60, top=0.07, sx=0.30, duree=54, pousse=1.04)
        notif(dur=170, nmax=3.4, vol=0.42, snd='tech/notifications/clic_instrument_01')
        n = kit.replique(D, 'hanane', 'Ils ont jamais arrêté de frapper à la porte.', dur=92)
        yield 54
        # chacun lève la tête vers la tour
        A.pose('neutre_tete_haute'); A.face = 1
        pm(A, haut=0.64, top=0.08, sx=0.30, label='PM Ashura lève la tête', duree=56, pousse=1.04)
        notif(dur=170, nmax=3.4, vol=0.42)
        yield n - 54
        yield 3
        SA.pose('main_en_visiere'); SA.face = 1
        pm(SA, haut=0.56, top=0.08, sx=0.30, label='PM Sasaki scrute', duree=32, pousse=1.04)
        notif(dur=140, nmax=3.4, vol=0.42, snd='tech/notifications/clic_instrument_01')
        yield 32
        # Evan se relève
        E.pose('un_genou_a_terre'); E.face = 1
        pm(E, haut=0.56, top=0.16, sx=0.32, label='PM Evan se relève', duree=60, pousse=1.03)
        notif(dur=130, nmax=3.4, vol=0.42)
        yield 12
        E.play('se_releve', fps=7, loop='once')
        sfx('combat/pas/pieds_traines_04', 0.5, at=E)
        yield 48
        # de dos : ils regardent la tour (le cadran décompte)
        EB.x = E.x
        poses((HN, 'de_dos'), (L, 'de_dos'), (SA, 'de_dos_debout'), (A, 'dos_trois_quarts'))
        K.pose('de_dos_debout')
        show(HN, EB, L, SA, A, K)
        cut('large', 'PL de dos vers la tour', 20.0, cam.cyg(3.4) + 64, 3.4, hc=95, duree=60, pousse=1.05, dof=1.0)
        sfx('puissance/debris/retombee_pierres_03', 0.3, at=-200)
        yield 52
        for e in st['notifs']:                                          # les notifications ressortent avant la vanne
            if e['t0'] + e['dur'] > D.f + 6: e['dur'] = D.f + 6 - e['t0']
        yield 8
        # plus près, toujours de dos : Hanane et Evan côte à côte face à la tour
        cut('moyen', 'PM de dos Hanane et Evan', (HN.x + EB.x) / 2, cam.cyg(7.0) + 52, 7.0, hc=80, duree=52, pousse=1.04, dof=1.0)
        yield 52
        # le cadran
        cadran('INSERT cadran', z=18.0, duree=46, pousse=1.06)
        sfx('ambiance/interieur/horloge_tic_tac_01', 0.36, dur=1.6, fo=0.4)
        yield 46

        # ============================================================ 5. la vanne (après l'espoir)
        show(*GROUPE)
        poses((A, 'neutre_tete_haute'), (HN, 'neutre_poings_sur_hanches'), (L, 'neutre_bras_croises'), (SA, 'neutre_profil'))
        A.face = -1; SA.face = -1; L.face = 1
        E.pose('neutre_profil_droite'); E.face = 1
        K.x = A.x + 62; K.face = -1
        deux(A, K, remplir=0.6, duree=95, pousse=1.02, label='P2 Erzo s\'assoit à côté d\'Ashura')
        K.x = A.x + 62
        D.move(K, x=A.x + 30, dur=14, e='out')
        K.play('marche', fps=12)
        sfx('combat/pas/pas_gravier_01', 0.45, at=K)
        yield 14
        K.play('assis_au_sol', fps=9, loop='once')
        sfx('combat/chutes/chute_legere_01', 0.5, at=K)
        yield 8
        yield kit.replique(D, 'erzo', 'Bienvenue chez les membres.', dur=58)
        K.pose('assis_au_sol', k=2)
        pm(K, haut=0.64, top=0.08, sx=0.55, duree=65)
        yield kit.replique(D, 'erzo', "C'est nul, hein ?", dur=48)
        yield 2
        A.face = 1
        A.pose('regard_baisse')
        pm(A, haut=0.64, top=0.06, sx=0.42, duree=73, pousse=1.03)
        yield 12
        yield kit.replique(D, 'ashura', '…Ta gueule.', dur=46, pose='face_camera')
        A.pose('face_camera')
        # Erzo, assis, content de lui ; Ashura garde son demi-sourire
        K.pose('assis_au_sol', k=3)
        deux(A, K, remplir=0.55, duree=50, pousse=1.03, label='P2 Erzo content')
        yield 50
        # la fin : les six dans les ruines, la tour au fond qui décompte
        poses((HN, 'neutre_poings_sur_hanches'), (L, 'neutre_bras_croises'), (SA, 'neutre_profil'))
        groupe(HN, E, L, SA, A, K, marge=0.07, pieds=0.9, duree=until(N), pousse=1.035, label='PG fin, la tour au fond', dof=1.4)
        yield 46
        SA.pose('idee_index_leve')                                     # raccord avec la scène 16 (« Attendez… »)
        sfx('combat/pas/pieds_traines_03', 0.4, at=SA)
        yield until(N)

    D.run(main())

    # ------------------------------------------------------------------ musique : A puis B au moment où Hanane prend la parole
    reps = D.kit['tl']['repliques']
    f_h = next(r['image'] for r in reps if r['perso'] == 'hanane')
    f_tour = next(c['image'] for c in D.kit['tl']['coupes'] if c['label'].startswith('PL de dos'))
    t_fondu = f_h / FPS + 0.4
    ofs_b = 44.6 - (f_tour / FPS - t_fondu)          # la montée de B (44,6 s) tombe sur le plan de dos vers la tour
    mus = musique_s15(t_fondu, ofs_b, N / FPS)
    kit.musique(D, mus, debut_s=0.0, db=-1.0, fondu_in=1.0, fondu_out=1.0,
                credit=f'{CREDIT_A} ; puis {CREDIT_B} (fondu enchaîné à {t_fondu:.1f} s ; B depuis {ofs_b:.1f} s)')
    D.kit['tl']['notifications'] = st['tl_notifs']
    D.kit['tl']['compte_a_rebours'] = dict(depart='09:00', image0=DEPART, fin=f'{sec_a(N - 1) // 60:02d}:{sec_a(N - 1) % 60:02d}',
                                          note=f'la scène 16 démarre à 07:55 (image N = {N / FPS:.1f} s ; {CR_S} s décomptées, horloge étirée)')
    D.kit['tl']['musique_fondu'] = dict(t_fondu_s=round(t_fondu, 2), b_depuis_s=round(ofs_b, 2))
    return D


def credits_musique():
    p = os.path.join(kit.OUT_FILM, NOM + '_credits.txt')
    if not os.path.exists(p): return
    txt = open(p, encoding='utf-8').read()
    if 'MUSIQUES (détail)' in txt: return
    txt += ('\nMUSIQUES (détail)\n'
            '  « Sad orchestral theme » — obscure music (Gichco), OpenGameArt — Licence CC0 1.0 (domaine public)\n'
            '    https://opengameart.org/content/sad-orchestral-theme — extrait depuis 0 s\n'
            '  « Heroic Minority » — Alexandr Zhelanov (https://soundcloud.com/alexandr-zhelanov), OpenGameArt — CC-BY 3.0\n'
            '    https://opengameart.org/content/heroic-minority — https://creativecommons.org/licenses/by/3.0/\n'
            '    modifications : extrait, fondu enchaîné avec le morceau précédent, niveau, baissé sous les voix\n')
    open(p, 'w', encoding='utf-8').write(txt)


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(10, 0), titre='Scène 15 — Ceux qui restent')
    credits_musique()
