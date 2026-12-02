"""SCÈNE 19 « Le retour du propriétaire » — 51,1 s (24:28 -> 25:19), sur SA musique (evan_erzo_vs_metallix_3m32) de 0,0 à
51,1 s exactement ; compte à rebours 03:32 -> 02:41 (dans le noyau de Metallix). La scène 20 enchaîne sur 51,1 s (Evan doré).

Calage (story/structure.md §5, carte assets/music/evan_erzo_vs_metallix_3m32.beats.json) :
  0-1,71 silence      le doigt de Sasaki appuie sur « Retirer l'autorisation » (puits des paramètres)
  1,71 coup d'intro   flash blanc : « AUTORISATION RETIRÉE » (le toit)
  3,97-9,1 riff       Metallix se brouille : « PERMISSIONS : RETIRÉES » ; « TRANSFERT DE PROPRIÉTÉ : ANNULÉ » ; la couronne revient
  9,1-12,8 sans basse Metallix se tape le torse : « Garde ton serveur. Il lui reste trois minutes. » ; Evan tape déjà
  12,79 la basse      « /unban Ink » envoyé ; colonne de pixels ; 14,34 (groove) Ink atterrit face à Metallix
  14,3-28 groove      Ink : « Le bannis pas. » … « Faut le péter. » ; 20,53 « /unban Darky » ; 22,08 la machine s'écrase ;
                      « C'EST QUI QUI M'A BANNI ?! … Ah. Lui. » ; Sasaki sort de la trappe
  28,27 / 29,82 / 31,37  rôles rendus sur les temps : Ashura (aura + chaos control jusqu'au toit, avec Luna), Luna (la flamme
                      se rallume), Ink (Fondateur) ; « Erzo, Hanane… vos rôles ? » / « Après… » / « Mais tu me le redonnes
                      après, hein ? » / « Garde-le. J'en ai jamais eu besoin. »
  42,2-51,1 section B « Invitations : réactivées » ; une notification par temps, compteur 8 -> 1 024 ; la cour se remplit ;
                      leur lumière monte vers Evan ; 50,92 Evan devient doré (dernières images de la scène)

  python3 -I scenes/s19_retour_proprio.py          -> out/film/s19.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s19_retour_proprio.py build    construction + timeline + crédits
  python3 -I scenes/s19_retour_proprio.py png [f…] images de contrôle + planche-contact
"""
import os, sys, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import backdrop  # noqa: F401  (avant kit : ordre d'enregistrement des décors)
from engine import kit, decor_tour as dt, decor_ecole as de, s19_retour as R
from engine.director import FPS
from engine.gfx import W, H, ease

NOM = 's19'
MUS = 'assets/music/evan_erzo_vs_metallix_3m32.wav'
N = 1533                                               # 51,1 s x 30 : la scène 20 enchaîne à 51,1 s de la musique
BEATS = json.load(open(os.path.join(ROOT, 'assets/music/evan_erzo_vs_metallix_3m32.beats.json')))['beats']


def fb(t):
    return int(round(t * FPS))


F_INTRO = fb(1.707)            # 51
F_RIFF = fb(3.97)              # 119
F_TAP1, F_TAP2 = fb(10.075), fb(10.462)
F_BASS = fb(12.79)             # 384 : la basse entre -> /unban Ink
F_GROOVE = fb(14.34)           # 430 : Ink atterrit
F_DK_SEND = fb(20.528)         # 616
F_DK_CRASH = fb(22.077)        # 662
F_ASH, F_LUNA, F_INKR = fb(28.27), fb(29.821), fb(31.37)
F_B = fb(42.201)               # 1266 : section B
F_GOLD = fb(50.921)            # 1528 : Evan devient doré
B_NOTIFS = [fb(t) for t in BEATS if 42.1 < t < 51.0][::2]      # « sur les douze temps de la section B » (demi-tempo) : 42,20 -> 50,72

# places sur le toit (la dalle est arrachée à gauche : trou x -268..104 ; les héros sont à droite, Metallix plane au-dessus du trou)
X = dict(metallix=-40.0, ink=116.0, evan=150.0, erzo=186.0, hanane=222.0, darky=258.0, machine=302.0, sasaki=276.0,
         ashura=-150.0, luna=-205.0)
_NOMS = ['Kévin', 'Inès', 'Nina', 'Yanis', 'Max', 'Lola', 'Sami', 'Tom', 'Mehdi', 'Clara', 'Lucas', 'Jade']
_COLS = ['#9ab0d8', '#e8a0b0', '#a8d8a0', '#f0c890', '#c0a8e0', '#f4b6c2', '#8fd0d8', '#e0b890']
PNJ = [(n, _COLS[i % len(_COLS)]) for i, n in enumerate(_NOMS)]
COMPTE = [9, 10, 48, 112, 180, 260, 390, 512, 650, 800, 930, 1024]          # fiche : 8 -> 48 -> 112 -> 260 -> 512 -> 800 -> 1 024
assert len(B_NOTIFS) == len(COMPTE) == len(PNJ) == 12


def build():
    R.register()
    D, S = kit.scene(images=N, vue=dt.bg('puits', 'bleu', efface=7))
    sfx = lambda nom, vol=1.0, **k: kit.sfx(D, nom, vol, **k)

    def rim_nuit(a, amt=0.45):
        S.rim(a, color='#cdbcff', amt=amt, light=(-0.5, 0.9), width=1, halo=0.12, keep_outline=True)

    # ------------------------------------------------------------------ acteurs
    SA = kit.acteur(D, 'sasaki', -131, face=1, pose='trois_quarts_bras_tendu_droite', contour=False)
    SA.y = 1786.0; SA.shadow = False
    M = kit.acteur(D, 'metallix', X['metallix'], face=1, pose='vol', contour=False); M.y = 26.0
    S.rim(M, color='#cfe6ff', amt=0.85, light=(-0.6, 0.8), width=1, halo=0.35)
    S.core(M, amt=0.85, dur=1)
    EA = kit.acteur(D, 'evan_alt', X['evan'], face=-1, pose='un_genou_a_terre', contour=False)
    E = kit.acteur(D, 'evan', X['evan'], face=-1, pose='neutre_profil', contour=False); E.visible = False
    I = kit.acteur(D, 'ink', X['ink'], face=-1, pose='pret_au_combat', contour=False); I.visible = False
    K = kit.acteur(D, 'erzo', X['erzo'], face=-1, pose='groggy', contour=False)
    HN = kit.acteur(D, 'hanane', X['hanane'], face=-1, pose='genoux_flechis', contour=False)
    DM = kit.acteur(D, 's19_machine', X['machine'], face=-1, pose='machine', contour=False); DM.visible = False
    DK = kit.acteur(D, 'darky', X['darky'], face=-1, pose='neutre', contour=False); DK.visible = False
    A = kit.acteur(D, 'ashura', X['ashura'], face=1, pose='garde_prete', contour=False); A.visible = False
    L = kit.acteur(D, 'luna', X['luna'], face=1, pose='en_garde', contour=False); L.visible = False
    for a in (EA, E, I, K, HN, DK, A, L, SA, DM):
        rim_nuit(a)
    ROOF = [M, EA, E, I, K, HN, DM, DK, A, L]
    for a in ROOF: a.vis0 = a.visible; a.visible = False

    kit.musique(D, MUS, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.0,
                credit='« Hide & Seek V2 (Rage Mode) x Shock The World » (mashup, tag miranaevan, made with suno) — musique fournie dans le pack')

    st = dict(notifs=[], cvals=None, compteur=None, aura_e=[], lum=0.0, sec=None)

    # ------------------------------------------------------------------ outils
    def until(f):
        return max(0, f - D.f)

    def cut(label, cx, cy, z, hc=30.0, plan='large', dur=None, douce=True, pousse=1.02, roll=0.0):
        kit._annule_triche(D)
        kit._coupe(D, plan, label, cx, cy, z, hc, dur, douce, pousse, roll)
        D.kit['cadre'] = None

    def cut_toit(label, cx, z, off=8.0, hc=30.0, plan='large', **k):
        cut(label, cx, D.cam.cyg(z) + off, z, hc, plan, **k)

    def toit(k_or=0.0):
        """le toit (dalle arrachée), compte à rebours sur ce qui reste du cadran, lumière nuit -> or (mix)"""
        sec = int(math.ceil(212 - D.f / FPS - 1e-6))
        bgd = dt.bg('toit', 'nuit', dalle=True, compte=sec, mix=('or', k_or) if k_or > 0.01 else None)
        kit.decor(D, bgd)

    def sur_toit():
        for a in ROOF: a.visible = a.vis0
        SA.visible = st.get('sa_toit', False)

    def montre(a, on=True):
        a.vis0 = on; a.visible = on

    def tween(a, n, e='io', **kv):
        s0 = {k: getattr(a, k) for k in kv}

        def g():
            for i in range(1, n + 1):
                u = ease(i / float(n), e)
                for k, v in kv.items(): setattr(a, k, s0[k] + (v - s0[k]) * u)
                yield 1
        kit.maintenant(D, g())

    def alt(on, pose=None, anim=None, fps=None):
        """Evan : planche evan_alt (on) ou evan (off), même place"""
        src, dst = (E, EA) if on else (EA, E)
        dst.x, dst.y, dst.d, dst.face = src.x, src.y, src.d, src.face
        montre(src, False); montre(dst, True)
        if anim: dst.play(anim, fps=fps, loop='once')
        elif pose: dst.pose(pose)
        return dst

    def compteur(v):
        if st['compteur'] is None:
            st['cvals'] = [(D.f, v)]
            e = D.ui('s19_compteur', None, vals=list(st['cvals']), f0=D.f, size=44)
            st['compteur'] = e
            return
        st['cvals'] = st['cvals'] + [(D.f, v)]
        st['compteur']['p']['vals'] = st['cvals']

    def notif(nom=None, who=None, texte='a rejoint le serveur', role=None, col=None, dur=70, snd='tech/notifications/pop_instrument_01', vol=0.5):
        for e in st['notifs']:
            if e['t0'] + e['dur'] > D.f:
                sl = e['p']['slot'] + 1
                e['p']['slot'] = sl; e['p']['moves'] = e['p']['moves'] + [(D.f, sl)]
        p = dict(texte=texte, f0=D.f, moves=[(D.f, 0)], slot=0, nmax=4.2)
        if who: p['who'] = who
        if nom: p['nom'] = nom
        if role: p['role'] = role
        if col: p['col'] = col
        e = D.ui('s19_notif', dur, **p)
        st['notifs'].append(e)
        if snd: sfx(snd, vol)
        return e

    def noyau(n, side=1, glitch=0.0):
        e = D.fx('s19_noyau', n, 'over', attach=M, off='core', f0=D.f, side=side, glitch=glitch)
        return e

    def crash_sec(x, power=1.0):
        """gros impact au sol (dessin de S.crash, sans ses sons : les sons passent par kit.sfx)"""
        D.fx('puff', 22, x=x + 14, y=0, kind='dust_l', vx=1.4); D.fx('puff', 22, x=x - 14, y=0, kind='dust_l', flip=True, vx=-1.4)
        D.fx('puff', 20, x=x, y=2, kind='dust_xl', scale=1.0)
        D.fx('ring', 12, 'under', x=x, y=0, r0=8, r1=90 * power, width=3.5)
        D.fx('debris', 30, x=x, y=3, n=int(14 * power), speed=6.5 * power ** 0.5, pal='metal', spread=150)
        D.fx('debris', 26, x=x, y=3, n=int(10 * power), speed=5.0, pal='rock', spread=160)
        D.decal('crater', x, 2, 20 * power)

    def poussiere(a, big=False):
        kk = 'dust_l' if big else 'dust_m'
        D.fx('puff', 16, x=a.x + 7, y=0, kind=kk, vx=1.0); D.fx('puff', 16, x=a.x - 7, y=0, kind=kk, flip=True, vx=-1.0)
        D.fx('ring', 10, 'under', x=a.x, y=0, r0=5, r1=64 if big else 40, width=2.0)

    def aura(a, scheme, power=1.0, n=None):
        es = S.aura(a, scheme, n or (N - D.f), power=power)
        for e in es: e['keep'] = True
        return es

    # ================================================================== le film
    def main():
        # ---------------------------------------------------------------- 1. le doigt (silence)
        st['sa_toit'] = False
        kit._coupe(D, 'gros', 'P1 PR la main de Sasaki sur « Retirer l\'autorisation »', -15.0, 1884.0, 4.6, 1806.0, 20, True, 1.0)
        D.cam.cut(cx=-15, cy=1884, z=4.6, hc=1806, auto_hc=False)
        D.cam.to(20, 'lin', zmul=1.05, cx=-40)
        yield 7
        D.bg = dict(dt.bg('puits', 'bleu', efface=7, presse=True)); D.bg['grade'] = dict(kit.GRADE_BG)
        sfx('tech/clavier/bouton_interface_02', 0.9)
        D.fx('ring', 10, 'over', x=-122, y=1806, r0=2, r1=22, width=2.5, color=(255, 255, 255))
        D.cam.punch(0.025)
        yield 6
        sfx('ambiance/coeur/battement_coeur_unique_01', 0.6)
        yield until(20)
        # P2 : Sasaki suspendu devant le panneau, il retient son souffle
        SA.pose('oups_main_devant_la_bouche'); SA.face = 1
        kit.gros_plan(D, SA, taille=0.95, duree=31, pousse=1.05, label='P2 GP Sasaki retient son souffle (silence)')
        yield until(36)
        sfx('ambiance/coeur/battement_coeur_unique_02', 0.55)
        yield until(F_INTRO)

        # ---------------------------------------------------------------- 2. coup d'intro : AUTORISATION RETIRÉE
        toit(); sur_toit(); SA.visible = False
        dt.cam_haute(D.cam, cx=40, z=2.3, hauteur=300)
        kit._coupe(D, 'large', 'P3 toit large : AUTORISATION RETIRÉE', D.cam.cx, D.cam.cy, D.cam.z, D.cam.hc, 49, False, 1.0)
        dt.cam_haute(D.cam, cx=40, z=2.3, hauteur=300)
        D.cam.to(49, 'out', zmul=1.08)
        D.flash(2, color=(255, 255, 255), alpha=1.0)
        D.ui('s19_bandeau', 49, texte='AUTORISATION RETIRÉE', sous='Nitro gratuit (Metallix) — par Sasaki', style='serveur', y=H * 0.40)
        D.cam.shake(26, 12)
        D.glitch(5, 0.45)
        M.jit = 2.0
        sfx('tech/machines/disjoncteur_coupure_01', 1.0)
        sfx('tech/glitch/champ_electromagnetique_03', 0.8, dur=1.6, fo=0.5)
        sfx('puissance/vent/aspiration_02', 0.6)
        sfx('ambiance/vent/vent_parc_01', 0.35, dur=50.0, fi=1.0, fo=0.0)
        D.fx('sparks', 18, 'over', x=M.x, y=M.y + 20, n=24, speed=6, scheme='red', spread=360)
        yield until(100)

        # ---------------------------------------------------------------- 3. le riff : Metallix se brouille
        cut('P4 PM Metallix qui grésille : PERMISSIONS RETIRÉES', M.x + 6, M.y + 20, 6.2, hc=M.y + 10, plan='large', dur=50, pousse=1.05)
        M.pose('face_vol')
        noyau(400, side=1, glitch=0.6)
        S.eyes(M, amt=0.9, dur=4)
        yield 4
        D.glitch(3, 0.5)
        yield until(F_RIFF)
        D.ui('s19_bandeau', 48, texte='PERMISSIONS : RETIRÉES', sous='bannir · enfermer · retirer un rôle : refusé', style='metallix', y=H * 0.80, size=96)
        sfx('tech/bips/acces_refuse_buzzer_02', 0.8)
        sfx('tech/glitch/interference_gsm_02', 0.6, dur=1.2, fo=0.4)
        D.glitch(4, 0.6)
        D.fx('sparks', 14, 'over', x=M.x, y=M.y + 24, n=18, speed=5, scheme='red', spread=360)
        D.cam.shake(14, 8)
        yield until(150)
        M.jit = 0.0
        # insert : TRANSFERT DE PROPRIÉTÉ : ANNULÉ (sur le temps 5,436)
        kit._coupe(D, 'insert', 'P5 insert : TRANSFERT DE PROPRIÉTÉ : ANNULÉ', D.cam.cx, D.cam.cy, D.cam.z, 30.0, 55, False, 1.0)
        D.ui('s19_discord', 55, mode='propriete', t_annule=fb(5.820) - 150, zoom=1.0, pousse=0.0014, foc=(1190, 520),
             secousses=[(fb(5.820) - 150, 14)])
        yield until(fb(5.820))
        sfx('tech/notifications/cloche_verre_01', 0.7)
        sfx('ambiance/papier/livre_ferme_01', 0.8)
        yield until(205)
        # insert : la liste des membres, la couronne revient à Evan (atterrit sur 7,753)
        kit._coupe(D, 'insert', 'P6 insert membres : la couronne revient à Evan', D.cam.cx, D.cam.cy, D.cam.z, 30.0, 57, False, 1.0)
        tc = fb(7.753) - 8 - 205
        D.ui('s19_discord', 57, mode='membres', t_couronne=tc, zoom=1.04, pousse=0.0009, foc=(800, 340))
        yield until(205 + tc)
        sfx('combat/whoosh/whoosh_moyen_02', 0.45)
        yield until(fb(7.753))
        sfx('tech/notifications/ding_metallophone_01', 0.8)
        yield until(262)

        # ---------------------------------------------------------------- 4. Evan se relève (les accents 9,1-9,9)
        sur_toit()
        cut('P7 Evan se relève', EA.x + 4, 16, 9.0, hc=18, plan='gros', dur=40, pousse=1.04)
        EA.pose('un_genou_a_terre')
        yield 6
        EA.play('se_releve', fps=9, loop='once')
        sfx('combat/pas/pas_baskets_01', 0.4)
        yield until(fb(9.114))
        D.cam.punch(0.035)
        st['aura_e'] = aura(EA, 'blue', power=0.35, n=N - D.f)
        sfx('puissance/charge/aura_02', 0.55)
        yield until(fb(9.694))
        D.cam.punch(0.03)
        yield until(300)

        # ---------------------------------------------------------------- 5. Metallix se tape le torse
        cut('P8 Metallix : Garde ton serveur', M.x + 14, M.y + 24, 10.0, hc=M.y + 18, plan='gros', dur=48, pousse=1.04)
        D.kit['cadre'] = M; D.kit['sx_parle'] = 0.42
        M.pose('face_vol')
        noyau(110, side=1)
        yield until(F_TAP1)
        M.pose('revers_de_main_de_face_en_vol', 0); S.core_blip(M, dur=6, peak=1.0)
        sfx('combat/metal/metal_choc_02', 0.75)
        kit.replique(D, 'metallix', 'Garde ton serveur. Il lui reste trois minutes.', dur=fb(12.62) - D.f, pos='bas')
        yield 6
        M.pose('face_vol')
        yield until(F_TAP2)
        M.pose('revers_de_main_de_face_en_vol', 0); S.core_blip(M, dur=6, peak=1.0)
        sfx('combat/metal/metal_choc_03', 0.75)
        yield 6
        M.pose('face_vol_tete_haute')
        yield until(348)
        # Evan, gros plan : il ne répond pas, il tape déjà
        alt(False, pose='sur_de_lui_yeux_mi_clos'); E.face = -1
        kit.gros_plan(D, E, duree=36, label='P9 GP Evan tape la commande')
        for e in st['aura_e']: e['attach'] = E
        D.ui('s19_saisie', 70, cmd='/unban Ink', t_type=10, t_send=F_BASS - 352, reponse='Ink a été débanni.', t_rep=4)
        yield until(362)
        sfx('tech/clavier/clavier_rapide_01', 0.5, dur=0.45, fo=0.1)
        yield until(F_BASS)

        # ---------------------------------------------------------------- 6. la basse : /unban Ink — colonne de pixels
        sfx('tech/clavier/bouton_interface_05', 0.8)
        compteur('6')
        cut('P10 la colonne de pixels (contre-plongée)', X['ink'] - 30, 70, 3.2, hc=4, plan='large', dur=26, pousse=1.04)
        D.fx('s19_colonne', 70, 'over', x=X['ink'], y=0.0, h=34, t_land=F_GROOVE - F_BASS - 2, col=(255, 235, 140), w=20)
        sfx('puissance/teleportation/magie_resonance_01', 0.9)
        sfx('puissance/vent/aspiration_01', 0.7)
        yield until(408)
        cut('P11 Ink se reforme dans la colonne', X['ink'], 30, 6.5, hc=20, plan='large', dur=22, pousse=1.05)
        montre(I); I.pose('sommet_du_saut'); I.y = 44.0; I.white = 1.0; I.alpha = 0.0; I.sx = 0.45; I.sy = 1 / 0.45; I.face = -1
        tween(I, F_GROOVE - 408 - 2, 'in', y=0.0, alpha=1.0, white=0.25)

        def etire(n=F_GROOVE - 408 - 2):          # étiré dans la colonne puis reformé (aire constante : sx * sy = 1)
            for i in range(1, n + 1):
                sxx = 0.45 + 0.55 * ease(i / float(n), 'out'); I.sx = sxx; I.sy = 1.0 / sxx
                yield 1
        kit.maintenant(D, etire())
        sfx('puissance/teleportation/magie_scintille_03', 0.7)
        yield until(F_GROOVE)
        # 14,34 : il atterrit
        I.y = 0.0; I.white = 0.0; I.pose('genou_a_terre')
        cut('P12 Ink atterrit face à Metallix', (I.x + M.x) / 2 + 30, D.cam.cyg(3.6) + 16, 3.6, hc=24, plan='large', dur=40, pousse=1.03)
        poussiere(I, big=False)
        D.fx('ring', 12, 'under', x=I.x, y=0, r0=6, r1=80, width=3.0)
        D.flash(1, color=(255, 255, 255), alpha=0.55)
        D.cam.shake(30, 8)
        sfx('combat/pas/atterrissage_beton_01', 1.0)
        sfx('puissance/teleportation/apparition_claque_01', 0.8)
        compteur('7')
        notif(who='ink', texte='a rejoint le serveur', role='membre', dur=96, snd='tech/notifications/ding_instrument_01', vol=0.6)
        yield 12
        I.pose('pret_au_combat')
        yield until(448)

        # ---------------------------------------------------------------- 7. Ink : « Faut le péter. »
        kit.plan_a_deux(D, I, E, duree=41, label='P13 Ink et Evan (Ink de dos à Evan, face à Metallix)')
        E.face = -1
        kit.replique(D, 'ink', 'Le bannis pas.', pos='bas')
        yield 22
        E.pose('regarde_en_bas')
        yield until(489)
        kit.gros_plan(D, I, duree=51, label='P14 GP Ink')
        kit.replique(D, 'ink', 'Le compte à rebours partirait avec lui dans la corbeille.', pose='reflexion')
        yield until(540)
        cut('P15 TGP le noyau qui décompte', M.x + 4, M.y + 24, 15.0, hc=M.y + 22, plan='gros', dur=46, pousse=1.06)
        D.kit['cadre'] = M; D.kit['sx_parle'] = 0.35
        noyau(46, side=1)
        S.core_pulse(M, n=2, period=22, peak=1.0)
        sfx('ambiance/interieur/horloge_tic_tac_01', 0.55, dur=1.5, fo=0.3)
        yield until(586)
        kit.gros_plan(D, I, duree=30, label='P16 GP Ink : Faut le péter')
        I.face = -1
        kit.replique(D, 'ink', 'Il est dans son noyau. Faut le péter.', pose='poing_serre', dur=fb(21.95) - D.f)
        D.ui('s19_saisie', 56, cmd='/unban Darky', t_type=6, t_send=F_DK_SEND - 590, reponse='Darky a été débanni.', t_rep=4)
        yield until(600)
        sfx('tech/clavier/clavier_bureau_01', 0.45, dur=0.4, fo=0.1)
        yield until(F_DK_SEND)
        sfx('tech/clavier/bouton_interface_05', 0.8)

        # ---------------------------------------------------------------- 8. /unban Darky : la machine tombe du ciel
        cut('P17 la machine de Darky tombe du ciel', X['machine'] - 50, 150, 2.6, hc=2, plan='large', dur=46, pousse=1.0)
        montre(DM); DM.pose('machine'); DM.y = 330.0; DM.rot = -10.0; DM.trail_n = 0; DM.face = -1
        D.fx('s19_colonne', 30, 'over', x=X['machine'], y=0.0, h=50, t_land=60, col=(255, 235, 140), w=40, n=40)
        tween(DM, F_DK_CRASH - D.f, 'in', y=0.0, rot=0.0)
        D.cam.to(F_DK_CRASH - D.f, 'in', cy=D.cam.cyg(3.2) + 30, z=3.2, cx=X['machine'] - 40)
        sfx('combat/whoosh/whoosh_lourd_03', 0.9, f=F_DK_CRASH - 14)
        sfx('puissance/grondements/passage_puissant_01', 0.7)
        yield until(F_DK_CRASH)
        DM.y = 0.0; DM.rot = 0.0; DM.trail_n = 0
        cut('P18 CRASH sur le toit', X['machine'] - 60, D.cam.cyg(3.4) + 14, 3.4, hc=20, plan='large', dur=40, pousse=1.02)
        crash_sec(X['machine'], 1.3)
        D.flash(2, color=(255, 255, 255), alpha=0.9)
        D.cam.shake(60, 14); D.cam.punch(0.07)
        sfx('puissance/metal/metal_fracas_02', 1.0)
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.9)
        sfx('combat/sol/debris_pierres_03', 0.8)
        compteur('8')
        notif(who='darky', texte='a rejoint le serveur', role='membre', dur=90, snd='tech/notifications/ding_instrument_01', vol=0.55)
        for a in (K, HN, EA, E, I): a.flash_t = 0
        K.pose('serieux_3_4'); HN.pose('neutre_poings_sur_hanches')
        yield until(684)
        # Darky sort de la machine
        DM.pose('vide')
        montre(DK); DK.x = X['machine'] - 8; DK.y = 40.0; DK.face = -1; DK.pose('ejecte_bras_en_l_air')
        tween(DK, 12, 'out', x=X['darky'], y=0.0)
        sfx('combat/whoosh/whoosh_moyen_05', 0.5)
        yield 12
        DK.pose('neutre')
        sfx('combat/pas/atterrissage_beton_02', 0.7)
        yield until(700)
        cut('P19 Darky : C\'EST QUI QUI M\'A BANNI ?!', DK.x - 8, D.cam.cyg(8.5) + 24, 8.5, hc=24, plan='gros', dur=60, pousse=1.04)
        D.kit['cadre'] = DK; D.kit['sx_parle'] = 0.55
        kit.replique(D, 'darky', "C'EST QUI QUI M'A BANNI ?!", geste='crie_poings_leves', fps=8, apres='poings_au_ciel_dents_serrees', pos='cri')
        D.cam.shake(12, 10)
        yield until(760)
        cut('P20 Metallix, impassible', M.x + 4, M.y + 24, 9.0, hc=M.y + 18, plan='gros', dur=21, pousse=1.0)
        M.pose('face_vol_tete_haute')
        D.kit['cadre'] = M
        yield until(781)
        cut('P21 Darky : …Ah. Lui.', DK.x - 6, D.cam.cyg(10.0) + 28, 10.0, hc=26, plan='gros', dur=40, pousse=1.03)
        D.kit['cadre'] = DK; D.kit['sx_parle'] = 0.55
        kit.replique(D, 'darky', '…Ah. Lui.', pose='pointe_du_doigt', apres='neutre', voix=1)
        yield until(822)

        # ---------------------------------------------------------------- 9. Sasaki sort de la trappe
        st['sa_toit'] = True
        SA.visible = True; SA.x = 252.0; SA.d = -96.0; SA.y = -20.0; SA.face = 1; SA.shadow = True
        SA.play('propulse_vers_le_haut', fps=12, loop='once')
        cut_toit('P22 Sasaki jaillit de la trappe', 255, 4.2, off=14, hc=26, dur=26, pousse=1.03)
        tween(SA, 14, 'out', y=26.0)
        sfx('puissance/vent/souffle_bref_02', 0.7)
        yield 14
        SA.pose('de_face_joie')
        tween(SA, 10, 'io', x=332.0, d=-24.0)                    # il retombe à côté de la machine (pas devant Darky)
        tween(SA, 10, 'in', y=0.0)
        DK.face = 1; DK.pose('sourire_moqueur')
        yield 10
        D.fx('puff', 12, x=SA.x + 5, y=0, kind='dust_s', vx=0.6, d=SA.d); D.fx('puff', 12, x=SA.x - 5, y=0, kind='dust_s', flip=True, vx=-0.6, d=SA.d)
        sfx('combat/pas/atterrissage_beton_02', 0.45)
        yield until(F_ASH)

        # ---------------------------------------------------------------- 10. les rôles reviennent sur les temps
        # Ashura (dans l'escalier, avec Luna) : son aura se rallume, il la prend et chaos control
        kit.decor(D, dt.bg('escalier', 'lampe'))
        for a in ROOF + [SA]: a.visible = False
        A.visible = True; L.visible = True
        A.x, A.d, A.face = -30.0, 0.0, 1; L.x, L.d, L.face = 12.0, 0.0, 1
        A.pose('colere_explose'); L.pose('regarde_en_haut_fixe')
        cut('P23 escalier : Ashura a reçu le rôle Staff', -10, D.cam.cyg(5.2) + 16, 5.2, hc=28, plan='large', dur=32, pousse=1.04)
        notif(who='ashura', texte='a reçu le rôle Staff', role='staff', dur=86, snd='tech/notifications/ding_metallophone_01', vol=0.6)
        ea = aura(A, 'red', power=1.1, n=34)
        D.fx('ring', 12, 'under', x=A.x, y=0, r0=6, r1=70, width=3.0, color=(40, 30, 220))
        D.cam.shake(22, 9)
        sfx('puissance/charge/aura_04', 0.85)
        sfx('puissance/electricite/arc_electrique_02', 0.5)
        yield 16
        A.face = 1
        A.play('chaos_control_disparition_sol', fps=24, loop='once')
        sfx('puissance/teleportation/disparition_pop_02', 0.8)
        yield 5
        D.fx('flash', 3, 'screen', color=(60, 40, 200), alpha=0.5)
        A.visible = False; L.visible = False
        S.stop(ea, 1)
        yield until(F_ASH + 32)
        # ils réapparaissent sur le toit, derrière Metallix (de l'autre côté du trou)
        toit(); sur_toit()
        montre(A); montre(L)
        A.x, A.d, A.face = X['ashura'], 170.0, 1; L.x, L.d, L.face = X['luna'], 170.0, 1
        A.play('chaos_control_reapparition_sol', fps=20, loop='once'); L.pose('accroupie_de_face_reception')
        cut_toit('P24 Ashura et Luna réapparaissent derrière Metallix', -60, 3.0, off=30, hc=60, dur=F_LUNA - D.f, pousse=1.02)
        D.fx('flash', 2, 'screen', color=(80, 60, 230), alpha=0.35)
        sfx('puissance/teleportation/apparition_claque_02', 0.8)
        M.face = -1; M.pose('vol')
        yield 6
        L.pose('en_garde')
        yield until(F_LUNA)
        # Luna : la flamme se rallume dans sa main
        L.d = 0.0; L.x = X['luna']; L.face = 1
        kit.gros_plan(D, L, taille=0.95, duree=46, pousse=1.05, label='P25 GP Luna : la flamme se rallume')
        notif(who='luna', texte='a reçu le rôle Staff', role='staff', dur=80, snd='tech/notifications/ding_metallophone_01', vol=0.6)
        L.play('allume_flamme_main', fps=8, loop='once')
        sfx('puissance/feu/allumage_briquet_01', 0.9)
        yield 6
        L.play('flamme_main_boucle', fps=10, loop='loop')
        sfx('puissance/feu/boule_de_feu_02', 0.7)
        yield 24
        L.pose('flamme_dans_la_paume_fixe')
        D.fx('flare', F_INKR - D.f, 'over', attach=L, off=(13.5, 17.0), size=60, scheme='fire')
        yield until(F_INKR)
        L.d = 170.0
        # Ink : rôle Fondateur, sa lueur cyan
        cut('P26 Ink a reçu le rôle Fondateur', I.x - 6, D.cam.cyg(7.0) + 30, 7.0, hc=26, plan='gros', dur=36, pousse=1.04)
        D.kit['cadre'] = I
        notif(who='ink', texte='a reçu le rôle Fondateur', role='fondateur', dur=80, snd='tech/notifications/ding_metallophone_01', vol=0.6)
        I.pose('pleine_puissance')
        aura(I, 'cyan', power=0.8)
        D.fx('ring', 12, 'under', x=I.x, y=0, r0=6, r1=60, width=3.0, color=(255, 230, 90))
        D.fx('debris', 30, x=I.x, y=2, n=10, speed=2.0, ang=90, spread=60, g=-0.02, pal='rock')
        sfx('puissance/charge/montee_puissance_03', 0.8)
        yield 18
        I.pose('pret_au_combat')
        yield until(975)

        # ---------------------------------------------------------------- 11. « vos rôles ? »
        alt(True, pose='neutre_profil_droite'); EA.face = 1
        for e in st['aura_e']: e['attach'] = EA
        kit.champ(D, EA, K, duree=56, label='P27 champ Evan : Erzo, Hanane… vos rôles ?')
        kit.replique(D, 'evan', 'Erzo, Hanane… vos rôles ?', acteur=EA, geste='parle', fps=9, apres='parle_bouche_fermee')
        yield until(1031)
        kit.contrechamp(D, K, EA, duree=80, label='P28 contrechamp Erzo : Après.')
        kit.replique(D, 'erzo', "Après. Là, j'ai besoin qu'il me lise pas.", pose='serieux_3_4', apres='serieux_3_4')
        yield until(1111)
        kit.gros_plan(D, EA, duree=14, label='P29 GP Evan hoche la tête')
        EA.pose('parle_bouche_fermee')
        yield until(1124)
        kit.gros_plan(D, K, duree=72, label='P30 GP Erzo : Mais tu me le redonnes après, hein ?')
        kit.replique(D, 'erzo', 'Mais tu me le redonnes après, hein ?', pose='gene_se_gratte_la_tete', apres='serieux_3_4')
        yield until(1196)
        HN.pose('regard_en_coin'); HN.face = -1
        kit.gros_plan(D, HN, duree=38, label='P31 GP Hanane : Garde-le.')
        kit.replique(D, 'hanane', "Garde-le. J'en ai jamais eu besoin.", pose='regard_en_coin', apres='neutre_poings_sur_hanches', dur=F_B - 2 - D.f)
        yield until(1234)
        EA.pose('sourire_malicieux'); EA.face = -1
        kit.gros_plan(D, EA, duree=28, label='P32 GP Evan sourit')
        yield until(F_B - 4)

        # ---------------------------------------------------------------- 12. section B : Invitations réactivées, la cour se remplit
        kit._coupe(D, 'insert', 'P33 insert : Invitations : réactivées', D.cam.cx, D.cam.cy, D.cam.z, 30.0, 34, False, 1.0)
        D.ui('s19_discord', 34, mode='invitations', t_on=4, zoom=1.0, pousse=0.0016, foc=(1190, 520), secousses=[(4, 16)])
        yield until(F_B)
        sfx('tech/clavier/bouton_interface_07', 0.9)
        sfx('tech/notifications/jingle_metallophone_01', 0.7)
        yield until(F_B + 30)
        # la foule : chacun arrive à son image (de plus en plus nombreux), dans la cour vue d'en haut
        import numpy as np
        rr = np.random.default_rng(19)
        gens = []
        arr = [B_NOTIFS[0]] * 1 + [B_NOTIFS[1]] * 1
        for k in range(2, len(B_NOTIFS)):
            arr += [B_NOTIFS[k] + int(rr.integers(-3, 4)) for _ in range(6 + 3 * k)]
        for j, fa in enumerate(arr):
            gens.append(dict(x=float(rr.uniform(-420, 760)), d=float(rr.uniform(-40, 560)), f=fa, col=R.PNJ_COLS[j % 8],
                             forme=int(rr.integers(0, 3)), face=int(rr.choice([-1, 1])), h=float(rr.uniform(26, 32))))
        st['gens'] = gens
        bgp = de.bg('plongee', 'nuit')
        kit.decor(D, bgp)
        for a in ROOF + [SA]: a.visible = False
        de.cam_plongee(D.cam, 170, z=2.6, hauteur=560, pieds=0.62)
        kit._coupe(D, 'large', 'P34 plongée : la cour se remplit', D.cam.cx, D.cam.cy, D.cam.z, D.cam.hc, 48, False, 1.0)
        de.cam_plongee(D.cam, 170, z=2.6, hauteur=560, pieds=0.62)
        D.cam.to(48, 'lin', zmul=1.05)
        D.fx('s19_foule', 1345 - D.f, 'under', gens=gens, f0=D.f, bg=dict(D.bg), lum=0.0)     # la foule n'existe que dans la cour
        sfx('ambiance/foule_reactions/acclamations_foule_01', 0.8, dur=(N - D.f) / FPS, fi=1.5, fo=0.0)
        yield until(1345)
        # le toit : ils regardent en bas ; les lumières montent
        toit(0.25); sur_toit()
        for a in (K, HN, DK, SA, I): a.face = 1
        EA.pose('neutre_profil_droite'); EA.face = 1
        K.pose('serieux_3_4'); K.face = -1
        cut_toit('P35 le toit : tout le monde regarde la cour', 170, 3.4, off=12, hc=40, dur=50, pousse=1.03)
        D.fx('s19_montee', 50, 'over', x=EA.x, y=EA.y + 20, rate=2.0, life=18, spread=W * 0.5, alpha=0.8)
        yield until(1395)
        # la cour, plus près : ils sautent, leur lumière s'allume
        kit.decor(D, bgp)
        for a in ROOF + [SA]: a.visible = False
        de.cam_plongee(D.cam, 260, z=3.6, hauteur=520, pieds=0.66)
        kit._coupe(D, 'large', 'P36 la cour : le vrai grand raid', D.cam.cx, D.cam.cy, D.cam.z, D.cam.hc, 45, False, 1.0)
        de.cam_plongee(D.cam, 260, z=3.6, hauteur=520, pieds=0.66)
        D.cam.to(45, 'lin', zmul=1.06)
        D.fx('s19_foule', 1440 - D.f, 'under', gens=gens, f0=D.f, bg=dict(D.bg), lum=1.0, hop_from=D.f)
        D.fx('s19_montee', 45, 'over', sx=W * 0.5, sy=-60, rate=4.0, life=20, spread=W * 0.55, alpha=0.9, curve=120)
        yield until(1440)
        # le toit : la lumière converge vers Evan, il se charge
        toit(0.5); sur_toit()
        alt(True, pose='charge_d_energie'); EA.face = -1
        cut_toit('P37 la lumière monte vers Evan', EA.x - 20, 5.0, off=24, hc=10, dur=50, pousse=1.05)
        D.fx('s19_montee', 95, 'over', x=EA.x, y=EA.y + 22, rate=5.0, life=16, spread=W * 0.6, alpha=0.75, glow_target=0.35)['keep'] = True
        S.stop(st['aura_e'], 4)
        st['aura_e'] = aura(EA, 'gold', power=0.5)
        sfx('puissance/charge/montee_puissance_06', 0.9)
        D.cam.shake(6, 40)
        yield until(1490)
        # gros plan : il devient doré sur 50,92
        cut('P38 GP Evan devient doré', EA.x, 24, 12.0, hc=20, plan='gros', dur=N - D.f, pousse=1.04)
        D.kit['cadre'] = EA
        sfx('puissance/charge/charge_longue_01', 0.8)
        yield until(F_GOLD - 6)
        EA.play('cri_de_puissance_de_face', fps=10, loop='once'); EA.face = -1
        yield until(F_GOLD)
        EA.skin = 'gold'
        D.flash(1, color=(255, 255, 255), alpha=1.0)
        D.flash(2, color=(255, 255, 255), alpha=0.35, delay=1)
        S.stop(st['aura_e'], 1)
        st['aura_e'] = aura(EA, 'gold', power=0.8)
        D.fx('rays', N - D.f, 'under', x=EA.x, y=EA.y + 18, n=14, len=1000, color=(90, 210, 255), alpha=0.28, spin=0.01, fadein=2)
        D.fx('ring', 8, 'over', x=EA.x, y=EA.y + 16, r0=10, r1=110, width=4.0, color=(120, 230, 255))
        D.cam.shake(40, 6); D.cam.punch(0.08)
        sfx('puissance/explosions/explosion_moyenne_02', 0.7)
        sfx('puissance/charge/aura_06', 0.9)
        yield D.N

    # éclairage : la lumière dorée du toit monte avec les arrivées (le décor est rafraîchi chaque seconde pour le cadran)
    def eclairage():
        while True:
            f = D.f
            for e in D.fxs:                     # une aura attachée suit son perso : invisible quand il est hors du lieu filmé
                if e['kind'] in ('aura', 'bolt') and e.get('attach') is not None:
                    if '_pw' not in e: e['_pw'] = e['p'].get('power', 1.0)
                    e['p']['power'] = e['_pw'] if e['attach'].visible else 0.0
            if isinstance(D.bg, dict) and str(D.bg.get('variant', '')).startswith('ecole.toit'):
                k = 0.0
                if f >= F_B: k = min(0.85, 0.2 + 0.65 * (f - F_B) / float(F_GOLD - F_B))
                if f >= F_GOLD: k = 1.0
                sec = int(math.ceil(212 - f / FPS - 1e-6))
                cur = D.bg.get('variant')
                want = dt.variante('toit', 'nuit', dalle=True, compte=sec)
                mix = D.bg.get('mix')
                if cur != want or (k > 0.01 and (mix is None or abs(mix[1] - k) > 0.02)):
                    toit(k)
            yield 1

    # notifications et compteur de la section B (un temps sur deux)
    def section_b():
        yield until(B_NOTIFS[0])
        for k, f in enumerate(B_NOTIFS):
            yield until(f)
            nom, col = PNJ[k]
            n_aut = COMPTE[k] - (COMPTE[k - 1] if k else 8) - 1
            txt = 'a rejoint le serveur' if n_aut <= 0 else f'et {n_aut} autres ont rejoint le serveur'
            notif(nom=nom, col=col, texte=txt, dur=62, snd=['tech/notifications/pop_instrument_01', 'tech/notifications/clic_instrument_01',
                                                          'tech/notifications/ding_instrument_01'][k % 3], vol=0.42)
            compteur(f'{COMPTE[k]:,}'.replace(',', ' '))
            if COMPTE[k] == 1024: st['compteur']['p']['gold'] = 1.0
            ev = EA if EA.visible else (E if E.visible else None)        # R1 : chaque arrivée donne un éclat à Evan
            if ev is not None:
                D.fx('flare', 7, 'over', attach=ev, off=(0.0, 18.0), size=110 + 8 * k, scheme='gold')

    D.go(eclairage(), 'fx')
    D.go(section_b(), 'fx')
    D.run(main())
    return D


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 0), titre='Scène 19 — Le retour du propriétaire')
