"""SCÈNE 14 « Confirmer » (story/structure.md §4, 17:55 -> 19:00, cible 65 s) — la cour au pied de la tour, la nuit (lune bleue +
projecteurs), puis le ciel qui se fend (violet, fissures rouges). DÉSESPOIR : aucune vanne, aucun combat.

  python3 -I scenes/s14_confirmer.py            construit, mixe, rend out/film/s14.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s14_confirmer.py build      construction + timeline + crédits
  python3 -I scenes/s14_confirmer.py png [f …]  images de contrôle pleine taille (out/film/s14_controle/) + planche

Raccord sc. 13 : Evan s'est arrêté net sur les toits ; Ashura, Luna, Sasaki sont en cage, le compte « BANNISSEMENT DANS 6 »
figé (il clignote) ; Erzo et Hanane à terre. Effets propres à la scène : engine/s14_confirmer.py (cage, fenêtre, liste des
membres, bannière, salons, chiffres du noyau, cadran).

Déroulé (fiche §4 sc. 14) :
  A  Metallix redescend des toits et se pose devant la porte de la tour ; Evan saute derrière lui (il ne vole jamais).
     Plan d'ensemble (2 s) : les trois cages qui clignotent sur 6, Erzo et Hanane à terre. Un battement de cœur, seul.
  B  « Transfère-moi le serveur. Et ils restent. » La fenêtre s'ouvre devant Evan, la même qu'au flash-back : « Transférer
     la propriété à l'application Metallix (autorisée par Sasaki) ? Cette action est irréversible. [Annuler] [Confirmer] ».
  C  Ashura : « Evan. Non. » / Luna : « Fais pas ça ! » Le curseur file vers [Annuler]… Metallix lève la main : le compte
     REPREND. Montage serré : la cage de Sasaki (5), Hanane à terre qui ne dit rien (elle connaît ce bouton : éclair
     sépia du jour où elle a cliqué), le curseur qui tremble au-dessus de [Confirmer], la cage de Sasaki (3… 2…),
     « …Pardon, Hanane. », le compte passe à 1, clic.
  D  « La propriété du serveur a été transférée à Metallix. » (la couronne change de nom). Les cages se défont. L'aura
     d'Evan meurt, l'image se désature d'un coup, il tombe à genou. Le ciel se fend (violet, fissures rouges) ; la musique
     entre (« Sad orchestral theme », première note sur la fissure).
  E  Metallix parle de lui pour la seule fois : « Mon serveur à moi est mort tout seul. » / « Un par un, ils sont
     partis. » / « Personne n'est resté. » … « Un serveur, c'est des données. » / « Et les données, ça se supprime. »
  F  Il s'envole au sommet de la tour (là où sont les paramètres) : « SUPPRESSION DU SERVEUR EN COURS : 09:00 — CORBEILLE
     INCLUSE » (sur la montée de la musique) ; « # règles » s'efface ; il pose la main sur son torse : « 09:00 » s'allume
     dans son noyau : « Et pour que personne l'annule… elle reste là. » ; le cadran de la tour devient le compte à
     rebours (09:00 : la scène 15 le reprend à 09:00).
Tempo des dialogues posé (kit.TEMPO_DIALOGUE = 1.3, PAUSE_DIALOGUE = 15) ; seul le montage du compte à rebours est serré.
"""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop as _bd  # noqa: F401  (ordre d'import des décors, comme dans les processus de rendu)
from engine import kit, decor_ecole as de, decor_tour as dt
from engine import s14_confirmer as _s14  # noqa: F401  (effets de la scène)
from engine.director import FPS, ease
from engine.gfx import W, H

kit.TEMPO_DIALOGUE = 1.3
kit.PAUSE_DIALOGUE = 15

NOM = 's14'
MUSIC = 'assets/music/libres/06_tristesse_perte/sad_orchestral_theme.flac'
T_ATTAQUE = 24.06                   # première note du morceau (s) : sur la fissure du ciel
T_MONTEE = 48.07                    # la montée (cordes + chœurs) : sur la bannière « SUPPRESSION »

GRADE_NUIT = dict(sat=1.08, con=1.5, mul=(0.76, 0.74, 0.72), curve=0.5, pivot=0.5, shadows=(16, -2, 0), highlights=(-12, 14, 22),
                  floor=(0.5, 0.72, (30, 8, 18)))          # étalonnage de nuit des scènes 11-13 (raccord)
GRADE_V = dict(kit.GRADE_BG); GRADE_V['sat'] = 0.98; GRADE_V['mul'] = (0.72, 0.75, 0.75)      # ciel fissuré (= sc. 15)
RIM_LUNE = dict(color='#c8dcff', amt=0.55, light=(-0.6, 1.0), width=1, halo=0.14, keep_outline=True)
RIM_V = dict(color='#efd2ff', amt=0.5, light=(-0.35, 1.0), width=1, halo=0.12, keep_outline=True)
RIM_M = dict(color='#cfe6ff', amt=0.85, light=(-0.6, 1.0), width=1, halo=0.4)

# au pied de la tour (vue « tour » : mur x ±135 à d 14, porte x 58…116) ; les persos derrière le plan 0 sont hors du mur
X = dict(evan=-58.0, metallix=58.0, sasaki=150.0, ashura=198.0, luna=262.0, erzo=-172.0, hanane=-238.0)
DD = dict(sasaki=-10.0, ashura=36.0, luna=66.0, erzo=30.0, hanane=58.0)
TXT = "Transférer la propriété à l'application Metallix (autorisée par Sasaki) ?"


CREDIT = ('« Sad orchestral theme » par Gichco (obscure music), OpenGameArt.org, CC0 1.0 (domaine public), '
          'https://opengameart.org/content/sad-orchestral-theme')
WORK = os.path.join(ROOT, 'work', 's14')


def musique_s14(f_entree, ofs, dur_s, fi=0.25):
    """silence jusqu'à l'image f_entree, puis le morceau à partir de ofs s (fondu d'entrée fi s) ; work/s14/musique_<…>.wav"""
    import soundfile as sf
    out = os.path.join(WORK, f'musique_{int(f_entree)}_{ofs:.2f}_{dur_s:.1f}.wav')
    if os.path.exists(out): return os.path.relpath(out, ROOT)
    os.makedirs(WORK, exist_ok=True)
    a, sr = sf.read(os.path.join(ROOT, kit._musique_48k(MUSIC)), dtype='float32')
    n = int(round((dur_s + 2.0) * sr))
    y = np.zeros((n, 2), np.float32)
    i0 = int(round(f_entree / FPS * sr)); j0 = int(round(ofs * sr))
    m = min(n - i0, len(a) - j0)
    seg = a[j0:j0 + m].copy()
    k = int(fi * sr)
    seg[:k] *= np.linspace(0, 1, k, dtype=np.float32)[:, None]
    y[i0:i0 + m] = seg
    sf.write(out, y, sr, subtype='FLOAT')
    return os.path.relpath(out, ROOT)


def build(N=2400):
    D, S = kit.scene(images=N, vue=de.bg('tour', 'nuit'))
    D.bg['grade'] = dict(GRADE_NUIT)
    D.post['vignette'] = 0.6
    cam = D.cam
    TL = D.kit['tl']
    TL.update(scene=14, titre='Confirmer', compte=[], plans=[], etat=dict(
        membres=6, debut='Ashura, Luna, Sasaki en cage (BANNISSEMENT DANS 6, figé) ; Erzo, Hanane à terre ; Evan proprio',
        fin='Metallix propriétaire ; cages défaites ; Evan à genou, sans aura ; salon # règles supprimé ; '
            'compte à rebours 09:00 dans le noyau de Metallix et sur le cadran de la tour (sc. 15 : 09:00)'))

    def acteur(cle, x, face, pose, d=0.0, rim=RIM_LUNE):
        a = kit.acteur(D, cle, x, face=face, d=d, pose=pose, contour=False)
        S.rim(a, **rim)
        return a

    M = acteur('metallix', X['metallix'], -1, 'vol', rim=RIM_M)
    E = acteur('evan', X['evan'], 1, 'tombe')
    EA = acteur('evan_alt', X['evan'], 1, 'colere_poing')
    SA = acteur('sasaki', X['sasaki'], -1, 'se_protege_peur', DD['sasaki'])
    A = acteur('ashura', X['ashura'], -1, 'blesse_debout', DD['ashura'])
    L = acteur('luna', X['luna'], -1, 'accroupie_tete_rentree', DD['luna'])
    L.pose('accroupie_tete_rentree', k=2)
    K = acteur('erzo', X['erzo'], 1, 'groggy', DD['erzo'])
    HN = acteur('hanane', X['hanane'], 1, 'accroupie', DD['hanane'])
    TOUS = [M, E, EA, SA, A, L, K, HN]
    GANG = [SA, A, L, K, HN]

    def show(*acts):
        for a in TOUS: a.visible = a in acts

    def now(gen, cat='act'):
        return kit.maintenant(D, gen, cat)

    def sfx(nom, vol=1.0, **k):
        return kit.sfx(D, nom, vol, **k)

    def triche_d(a, d=0.0):
        """profondeur trichée le temps d'un plan serré (annulée au cadrage suivant du kit)"""
        if a not in D.kit['triche']: D.kit['triche'][a] = (a.x, a.d)
        a.d = d

    def cut(label, cx, cy, z, hc=30.0, plan='moyen', duree=None, pousse=1.03, douce=True):
        kit._annule_triche(D)
        r = kit._coupe(D, plan, label, cx, cy, z, hc, duree, douce, pousse)
        D.kit['cadre'] = None
        TL['plans'].append(dict(image=D.f, label=label, z=round(z, 2)))
        return r

    def cadre(a, z, sx=0.5, sy=0.5, label=None, hc=24.0, plan='moyen', duree=None, pousse=1.03, ref='bbox', triche=()):
        """le centre de l'image affichée de `a` (ou ses pieds : ref='pieds') à (sx, sy) de l'écran, zoom z ; `triche` :
        persos ramenés à la profondeur 0 le temps du plan (après la coupe, qui annule les triches précédentes)"""
        x0, x1, y0, y1 = kit.bbox(a)
        wy = (y0 + y1) / 2 if ref == 'bbox' else a.y
        r = cut(label or f'{plan} {a.char}', (x0 + x1) / 2 - (sx - 0.5) * W / z, wy - (0.5 - sy) * H / z, z, hc=hc,
                plan=plan, duree=duree, pousse=pousse)
        for b in triche: triche_d(b)
        return r

    def horloge(z, hc, y_ecran):
        """cy (vue cour) qui met le centre du cadran de la tour à y_ecran px ; -> (cy, rayon px)"""
        T = de.TOUR

        def Y(cy):
            P = de.Proj(dict(cx=0.0, cy=cy, z=z, roll=0.0, hc=hc), 'cour', 1.0, W, H, 0.0, 0.0)
            return P.pt(0.0, T['hor_y'], T['d'])[1], T['hor_r'] * P.s(T['d'])
        y0, r = Y(0.0); y1, _ = Y(100.0)
        return (y_ecran - y0) * 100.0 / (y1 - y0), r

    def hc_horloge(cx, cy, z, y_ecran):
        """hauteur de caméra (vue cour) qui met le cadran à y_ecran px pour ce cadrage"""
        T = de.TOUR
        best = None
        for hc in range(60, 1400, 5):
            P = de.Proj(dict(cx=cx, cy=cy, z=z, roll=0.0, hc=float(hc)), 'cour', 1.0, W, H, 0.0, 0.0)
            e = abs(P.pt(0.0, T['hor_y'], T['d'])[1] - y_ecran)
            if best is None or e < best[0]: best = (e, float(hc))
        return best[1]

    def gp(a, label=None, **kw):
        r = kit.gros_plan(D, a, label=label or f'GP {a.char}', **kw)
        TL['plans'].append(dict(image=D.f, label=label or f'GP {a.char}', z=round(r['z'], 2)))
        return r

    def set_decor(bg, grade):
        old = D.bg
        D.bg = bg; D.bg['grade'] = dict(grade)
        for k in ('dof', 'blur_x', 'dim'):
            if k in old and k not in bg: D.bg[k] = old[k]

    # ------------------------------------------------------------------ étalonnage animé (désaturation) + aura d'Evan
    SAT = dict(v=1.0)

    def sat_task():
        last = None
        while True:
            v = round(SAT['v'], 3)
            if v != last:
                D.post['grade'] = dict(kit.GRADE_POST, sat=v); last = v
            yield 1
    now(sat_task(), 'fx')

    def ramp(dct, key, v1, n, e='io', delay=0):
        def g():
            if delay: yield delay
            v0 = dct[key]
            for i in range(1, n + 1):
                dct[key] = v0 + (v1 - v0) * ease(i / float(n), e)
                yield 1
        now(g(), 'fx')

    AUR = dict(a=E, pw=0.32)
    aura_e = D.fx('aura', N, 'under', attach=E, scheme='blue', h=E.sh.stand_h * 1.45, w=E.sh.stand_w * 0.85, power=0.0)
    aura_e['keep'] = True

    def aura_task():
        """l'aura bleue presque éteinte (six membres) crachote ; elle meurt au clic"""
        r = np.random.default_rng(14)
        while True:
            a = AUR['a']
            aura_e['attach'] = a
            aura_e['p']['h'] = a.sh.stand_h * 1.45; aura_e['p']['w'] = a.sh.stand_w * 0.85
            pw = AUR['pw'] if a.visible else 0.0
            fl = 0.72 + 0.28 * math.sin(D.f * 0.7) + (0.25 if r.random() < 0.08 else 0.0)
            aura_e['p']['power'] = pw * fl
            yield 1
    now(aura_task(), 'fx')

    # ------------------------------------------------------------------ les cages (compte piloté ici)
    CG = dict(R=None, stop=None, tick_f=-100, n=6, lab=None, alpha=1.0)
    CAGES = []                                  # (acteur, effet)

    def cages():
        for a in (SA, A, L):
            hv = a.sh.stand_h
            w = max(a.sh.stand_w * 1.6, hv * 0.85); h = hv * 1.32
            prm = dict(w=w, h=h, bars=7, n=6, blink=True, f0=D.f, tick_f=-100, lab_dy=4.0)
            for part, layer in (('back', 'under'), ('front', 'over')):
                e = D.fx('s14_cage', N, layer, attach=a, part=part, **prm)
                e['keep'] = True
                CAGES.append((a, e))
    cages()

    def cage_task():
        while True:
            if CG['R'] is not None and CG['stop'] is None:
                k = D.f - CG['R']
                if k >= 0:
                    CG['n'] = max(1, 5 - k // 30)
                    if k % 30 == 0 and k <= 120:
                        CG['tick_f'] = D.f
                        TL['compte'].append(dict(image=D.f, n=CG['n']))
            for a, e in CAGES:
                p = e['p']
                p['hide'] = not a.visible
                p['label'] = (a is SA) if CG['lab'] is None else (a is CG['lab'])
                p['alpha'] = CG['alpha']
                p['n'] = CG['n']; p['tick_f'] = CG['tick_f']
                p['blink'] = CG['R'] is None or D.f < CG['R']
            yield 1
    now(cage_task(), 'fx')

    def ticks(R):
        """les bips du compte (5, 4, 3, 2, 1) : programmés dès qu'il reprend"""
        for i in range(5):
            sfx('tech/bips/bip_montre_01', 0.55 + 0.08 * i, f=R + 30 * i)
            sfx('ambiance/coeur/battement_coeur_unique_01', 0.45 + 0.08 * i, f=R + 30 * i + 1)

    def fenetre(dur, **p):
        prm = dict(texte=TXT, avatar='metallix', ring='#d00000', fin_douce=False, ouverture=0)
        prm.update(p)
        e = D.ui('s14_fenetre', dur, **prm)
        return e

    def until(f):
        return max(0, int(f) - D.f)

    def poussiere(a, k):
        """petit nuage de poussière aux pieds (atterrissage contrôlé, pas un impact)"""
        for sd in (-1, 1):
            D.fx('puff', 20, 'over', x=a.x + sd * 7.0, y=1.0, kind='smoke_m', scale=k, vy=0.15, alpha=0.4)

    # ==================================================================================== LA SCÈNE
    def main():
        sfx('ambiance/nuit/grillons_01', 0.16, dur=18.0, fi=1.5, fo=4.0)
        sfx('ambiance/coeur/battement_coeur_lent_01', 0.62, dur=20.0, fi=0.4, fo=0.3)
        sfx('ambiance/coeur/battement_coeur_02', 0.55, f=590, dur=1.4, fi=0.2, fo=0.3)

        # ---------------------------------------------------------------- A. il se pose ; Evan saute derrière lui
        show(M, E, *GANG)
        M.y = 110.0; M.pose('vol')
        E.y = 260.0
        cut('A1 PM la tour : il se pose', 0.0, 66.0, 5.6, hc=34, duree=62, pousse=1.025)
        S.thrusters(M, 30, power=0.8)
        sfx('puissance/vent/souffle_propulseur_01', 0.4, at=M, dur=1.1, fo=0.4)
        D.go(D.move(M, y=0.0, dur=24, e='out3'))
        yield 24
        M.pose('neutre')                                          # se_pose : r2_1 -> r2_10 (pieds à plat)
        poussiere(M, 0.18)
        sfx('combat/pas/atterrissage_beton_01', 0.55, at=M)
        yield 8
        E.play('tombe', fps=12, loop='once')
        D.go(D.move(E, y=0.0, dur=11, e='in'))
        yield 11
        E.play('atterrit', fps=18, loop='once')
        poussiere(E, 0.24)
        sfx('combat/pas/atterrissage_beton_02', 0.6, at=E)
        yield 12
        E.pose('neutre_profil')
        yield 7
        # A2 : plan d'ensemble (2 s) : les cages clignotent sur 6
        cut('A2 PL au pied de la tour', 40.0, 92.0, 3.4, hc=38, duree=60, pousse=1.03)
        yield 60

        # ---------------------------------------------------------------- B. l'offre
        M.pose('main_tendue_tete_basse')
        gp(M, label='B1 GP Metallix : l\'offre', duree=120, pousse=1.04)
        S.eyes(M, 0.8, 8)
        yield 6
        n = kit.replique(D, 'metallix', 'Transfère-moi le serveur. Et ils restent.')
        yield n
        # B2 : Evan (la fenêtre s'ouvre devant lui)
        show(M, EA, *GANG)
        AUR['a'] = EA
        EA.pose('colere_poing'); EA.jit = 0.6
        gp(EA, label='B2 GP Evan : la fenêtre s\'ouvre', duree=60, pousse=1.03)
        yield 14
        fenetre(46, echelle=0.58, pos=(W * 0.69, H * 0.44), voile=0.22, ouverture=7, curseur=False)
        sfx('tech/notifications/ding_instrument_grave_01', 0.55)
        sfx('tech/glitch/interference_hf_01', 0.18, dur=0.5, fo=0.3)
        yield 46
        EA.jit = 0.0
        # B3 : la fenêtre (le temps de la lire)
        show(M, E, *GANG)
        AUR['a'] = E
        E.pose('neutre_profil')
        kit.plan_a_deux(D, E, M, duree=112, pousse=1.02, label='B3 la fenêtre (plan à deux derrière)')
        fenetre(112, voile=0.58, path=[(0, 'depart'), (40, 'depart'), (96, 'entre')])
        yield 112

        # ---------------------------------------------------------------- C. les supplications
        show(A)
        A.pose('poings_serres')
        gp(A, label='C1 GP Ashura (cage)', duree=74, pousse=1.035)
        triche_d(A)
        CG['lab'] = A; CG['alpha'] = 0.6
        n = kit.replique(D, 'ashura', 'Evan. Non.')
        yield n + 4
        show(L)
        L.pose('au_sol_tend_la_main')
        CG['lab'] = L
        x0, x1, y0, y1 = kit.bbox(L)
        cadre(L, 0.42 * W / max(1.0, x1 - x0), sx=0.52, sy=0.50, label='C2 GP Luna à terre (cage)', plan='gros', duree=76,
              pousse=1.035, hc=14.0, triche=(L,))
        n = kit.replique(D, 'luna', 'Fais pas ça !')
        yield n + 4
        # C3 : le curseur file vers [Annuler]… et s'y pose
        show(M, E, *GANG)
        CG['lab'] = None; CG['alpha'] = 1.0
        kit.plan_a_deux(D, E, M, duree=46, pousse=1.02, label='C3 la fenêtre : vers Annuler')
        fenetre(46, voile=0.58, path=[(0, 'entre'), (24, 'annuler')], trem=[(0, 0.0), (20, 0.0), (46, 2.0)])
        yield 46
        # C4 : Metallix lève la main : le compte reprend
        M.pose('neutre')
        gp(M, label='C4 GP Metallix lève la main', duree=24, pousse=1.05)
        yield 4
        M.play('leve_la_main', fps=10, loop='once')
        sfx('tech/servos/mecanisme_robot_01', 0.4, at=M, dur=0.6, fo=0.2)
        yield 8
        S.eyes(M, 1.0, 10, streak=0.5)
        sfx('tech/glitch/interference_hf_02', 0.3, dur=0.5, fo=0.2)
        yield 10
        R = D.f + 6
        CG['R'] = R
        D.kit['R'] = R
        ticks(R)
        sfx('ambiance/coeur/battement_coeur_rapide_01', 0.6, f=R - 4, dur=(148 + 4) / FPS, fi=0.1, fo=0.05)

        # ---------------------------------------------------------------- montage du compte (5… 4… 3… 2… 1)
        # M1 : la cage de Sasaki : 6 -> 5
        show(SA, A, L)
        cadre(SA, 14.0, sx=0.5, sy=0.56, label='M1 cage Sasaki : 5', plan='moyen', duree=30, pousse=1.05, hc=22.0, triche=(SA,))
        yield until(R + 24)
        # M2 : Hanane à terre ne dit rien (elle connaît ce bouton)
        show(HN)
        cadre(HN, 30.0, sx=0.40, sy=0.52, label='M2 GP Hanane (silence)', plan='gros', duree=30, pousse=1.07, hc=16.0,
              triche=(HN,))
        yield until(R + 54)
        # M3 : éclair sépia : le jour où elle a cliqué (la même fenêtre, pour Evan)
        cut('M3 souvenir sépia : Transférer la propriété à Evan', 0.0, 40.0, 3.4, hc=38, plan='insert', duree=12, douce=False)
        fenetre(12, texte=None, cible='Evan', avatar='evan', ring='#f0b232', sepia=True, voile=0.0,
                path=[(0, 'confirmer')], t_clic=6)
        sfx('tech/clavier/souris_clic_02', 0.35, f=D.f + 6)
        yield until(R + 66)
        # M4 : le curseur quitte [Annuler], glisse sur [Confirmer] et tremble
        show(M, E, *GANG)
        cut('M4 TGP curseur sur Confirmer', 0.0, 40.0, 3.4, hc=38, plan='insert', duree=20, douce=False)
        fenetre(20, voile=0.62, echelle=1.42, pos=(W / 2, H * 0.47), path=[(0, 'annuler'), (12, 'confirmer')],
                trem=[(0, 0.0), (10, 0.0), (20, 6.0)], hover_conf=1.0)
        yield until(R + 86)
        # M5 : la cage de Sasaki : 3… 2…
        show(SA, A, L)
        cadre(SA, 18.0, sx=0.5, sy=0.62, label='M5 cage Sasaki : 3… 2…', plan='moyen', duree=18, pousse=1.06, hc=22.0,
              triche=(SA,))
        yield until(R + 102)
        # M6 : « …Pardon, Hanane. » (le compte passe à 1 hors champ)
        show(EA)
        AUR['a'] = EA
        EA.pose('ferme_les_yeux', k=0)
        gp(EA, label='M6 GP Evan : Pardon, Hanane', duree=36, pousse=1.06, taille=0.9, tete=0.10, cote=0.28)
        n = kit.replique(D, 'evan', '…Pardon, Hanane.', acteur=EA, geste='ferme_les_yeux', fps=5, dur=44)
        EA.jit = 0.5
        yield until(R + 146)
        EA.jit = 0.0
        # M7 : clic
        show(M, E, *GANG)
        cut('M7 TGP clic sur Confirmer', 0.0, 40.0, 3.4, hc=38, plan='insert', duree=14, douce=False)
        fenetre(14, voile=0.62, zoom=[(0, 2.6), (14, 2.75)], focus='confirmer', path=[(0, 'confirmer')], textes=False,
                trem=[(0, 7.0), (2, 0.0)], t_clic=2, hover_conf=1.0)
        sfx('tech/clavier/souris_clic_01', 0.9, f=D.f + 2)
        D.kit['f_clic'] = D.f + 2
        yield 2
        CG['stop'] = D.f
        TL['compte'].append(dict(image=D.f, n=CG['n'], note='clic : le compte s\'arrête (à 1, deux images avant 0)'))
        yield 12

        # ---------------------------------------------------------------- D. le transfert
        # D1 : la couronne change de nom (liste des membres) ; message système
        show(M, E, *GANG)
        AUR['a'] = E
        M.pose('main_tendue'); M.face = -1
        x0, x1, y0, y1 = kit.bbox(M)
        cadre(M, 15.0, sx=0.30, sy=0.47, label='D1 Metallix + liste : la couronne change de nom', plan='moyen', duree=92,
              pousse=1.03, hc=30.0)
        D.ui('s14_liste', 92, t_swap=16, t_msg=36)
        sfx('tech/glitch/interference_hf_03', 0.3, f=D.f + 14, dur=0.6, fo=0.3)
        sfx('tech/notifications/ding_instrument_grave_01', 0.6, f=D.f + 36)
        yield 92
        # D2 : les cages se défont
        show(SA, A, L, M, E)
        cut('D2 les cages se défont', 214.0, 36.0, 8.6, hc=28, duree=52, pousse=1.03)
        for i, (a, e) in enumerate(CAGES):
            e['p']['van'] = (D.f - e['t0']) + 6 + 3 * [SA, A, L].index(a)
        sfx('tech/glitch/champ_electromagnetique_01', 0.4, f=D.f + 6, dur=0.9, fo=0.4)
        sfx('puissance/electricite/court_circuit_01', 0.35, f=D.f + 7)
        yield 24
        SA.pose('de_face_tete_basse'); A.pose('regard_baisse')
        yield 28
        # D3 : l'aura d'Evan meurt, le monde perd ses couleurs d'un coup ; il tombe à genou
        show(EA)
        AUR['a'] = EA
        EA.pose('essouffle')
        cadre(EA, 19.0, sx=0.42, sy=0.84, ref='pieds', label='D3 PM Evan : l\'aura meurt, à genou', plan='moyen', duree=92,
              pousse=1.04, hc=20.0)
        yield 8
        ramp(AUR, 'pw', 0.0, 6, 'in')
        D.fx('sparks', 14, 'over', x=EA.x, y=EA.y + EA.sh.stand_h * 0.6, n=10, speed=0.01, scheme='blue', ang=-90, spread=120,
             g=0.002)
        ramp(SAT, 'v', 0.12, 4, 'out')
        sfx('puissance/electricite/disjoncteur_01', 0.7)
        sfx('ambiance/coeur/battement_coeur_unique_02', 0.8, f=D.f + 2)
        yield 16
        EA.play('abattu_plie_en_avant', fps=6, loop='once')
        yield 22
        EA.pose('un_genou_a_terre')
        D.fx('puff', 22, 'over', x=EA.x + 4, y=1.0, kind='smoke_m', scale=0.28, vy=0.3, alpha=0.4)
        sfx('combat/chutes/chute_legere_01', 0.55, at=EA)
        yield 46
        # D4 : le ciel se fend (violet, fissures rouges) ; la musique entre
        show(M, EA, *GANG)
        cut('D4 le ciel se fend', 20.0, 222.0, 3.3, hc=24, duree=84, pousse=1.03)
        D.kit['f_ciel'] = D.f + 4
        sfx('puissance/foudre/tonnerre_lointain_01', 0.55, f=D.f + 2)
        sfx('puissance/verre/glace_craque_01', 0.6, f=D.f + 5)
        sfx('puissance/verre/glace_craque_02', 0.45, f=D.f + 26)

        def ciel():
            yield 4
            for i in range(1, 37):
                b = dt.bg('tour', 'nuit', mix=('violet', ease(i / 36.0, 'io')))
                set_decor(b, GRADE_NUIT)
                yield 1
        now(ciel(), 'fx')
        ramp(SAT, 'v', 0.55, 60, 'io', delay=10)
        yield 84

        # ---------------------------------------------------------------- E. « Mon serveur à moi est mort tout seul. »
        set_decor(dt.bg('tour', 'violet'), GRADE_V)
        for a in TOUS: S.rim(a, **(RIM_M if a is M else RIM_V))
        M.pose('regard_bas'); M.face = -1
        gp(M, label='E1 GP Metallix : mon serveur', duree=110, pousse=1.03)
        yield 8
        n = kit.replique(D, 'metallix', 'Mon serveur à moi est mort tout seul.')
        yield n
        show(M, EA)
        kit.champ(D, M, EA, duree=100, pousse=1.02, label='E2 champ Metallix / Evan à genou')
        n = kit.replique(D, 'metallix', 'Un par un, ils sont partis.')
        yield n
        M.pose('neutre_trois_quarts'); M.face = 1                 # il se détourne
        show(M)
        gp(M, label='E3 GP Metallix détourné', duree=100, pousse=1.04)
        yield 6
        n = kit.replique(D, 'metallix', "Personne n'est resté.")
        yield n + 12
        # E4 : Evan, silence
        show(EA)
        gp(EA, label='E4 GP Evan à genou (silence)', duree=48, pousse=1.05, taille=1.0, tete=0.2)
        yield 48
        # E5 / E6 : « Un serveur, c'est des données. » / « Et les données, ça se supprime. »
        show(M, EA, *GANG)
        M.face = -1; M.pose('index_leve')
        kit.plan_a_deux(D, EA, M, duree=100, pousse=1.025, label='E5 plan à deux : des données')
        n = kit.replique(D, 'metallix', "Un serveur, c'est des données.")
        yield n
        M.pose('main_tendue_tete_haute')
        gp(M, label='E6 GP Metallix : ça se supprime', duree=100, pousse=1.04)
        n = kit.replique(D, 'metallix', 'Et les données, ça se supprime.')
        yield n

        # ---------------------------------------------------------------- F. la suppression
        # F1 : il décolle (la caméra le suit vers le haut)
        show(M, EA, *GANG)
        M.pose('vol')
        cut('F1 il s\'envole', 30.0, 46.0, 5.2, hc=30, duree=40, douce=False)
        S.thrusters(M, 40, power=1.2)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.6, at=M)
        for i in range(3):
            D.fx('puff', 26, 'over', x=M.x + (i - 1) * 14, y=2.0, kind='smoke_m', scale=0.35, vy=0.2, alpha=0.5, delay=2 + i)
        D.go(D.move(M, y=330.0, dur=30, e='in'))
        cam.to(34, 'in', cy=200.0)
        yield 40
        # F2 : au sommet de la tour (vue cour) : la bannière, sur la montée de la musique
        set_decor(dt.bg('cour', 'violet'), GRADE_V)
        show(M)

        def au_dessus_du_cadran(cy, z, yc, r):
            """Metallix en vol juste au-dessus du cadran (plan 0 triché devant la tour lointaine)"""
            M.x = 0.0; M.face = -1
            x0, x1, y0, y1 = kit.bbox(M)
            M.y += cy + (H / 2 - (yc - r - 10)) / z - y0
        z2, hc2 = 4.6, 300.0
        cy2, r2 = horloge(z2, hc2, H * 0.55)
        M.pose('vol_tete_basse'); M.y = 0.0
        au_dessus_du_cadran(cy2, z2, H * 0.55, r2)
        cut('F2 PL la tour : SUPPRESSION 09:00', 0.0, cy2, z2, hc=hc2, duree=104, pousse=1.03)
        S.thrusters(M, 104, power=0.6)
        sfx('puissance/vent/souffle_propulseur_02', 0.3, at=M, dur=3.4, fi=0.3, fo=1.0)
        yield 10
        D.kit['f_banniere'] = D.f
        D.ui('s14_banniere', 94, y=0.80)
        sfx('tech/glitch/interference_hf_04', 0.4, dur=0.7, fo=0.3)
        sfx('tech/bips/buzzer_continu_grave_01', 0.35, dur=1.6, fo=0.6)
        yield 94
        # F3 : « # règles » s'efface (la suppression avance salon par salon)
        z3, hc3 = 7.0, 420.0
        cy3, r3 = horloge(z3, hc3, H * 0.70)
        M.y = 0.0
        au_dessus_du_cadran(cy3, z3, H * 0.70, r3)
        cut('F3 # règles supprimé', -40.0, cy3, z3, hc=hc3, duree=82, pousse=1.03)
        S.thrusters(M, 82, power=0.6)
        D.ui('s14_salons', 82, t_del=16, msg='# règles a été supprimé')
        sfx('tech/glitch/interference_gsm_01', 0.35, f=D.f + 8, dur=0.9, fo=0.3)
        sfx('tech/bips/erreur_instrument_01', 0.45, f=D.f + 28)
        yield 82
        # F4 : il pose la main sur son torse : 09:00 s'allume dans son noyau (le cadran derrière lui)
        M.pose('vol')
        h_ = kit.hauteur_debout(M); z4 = 1.15 * H / h_
        cx4 = M.x - (0.64 - 0.5) * W / z4; cy4 = M.y + h_ - (0.5 - 0.11) * H / z4
        hc4 = hc_horloge(cx4, cy4, z4, H * 0.80)
        gp(M, label='F4 GP Metallix : le noyau', duree=130, pousse=1.04, hc=hc4)
        S.thrusters(M, 130, power=0.5)
        n = kit.replique(D, 'metallix', "Et pour que personne l'annule… elle reste là.")
        yield 22
        M.pose('r32_10')                                          # bras replié en travers de la poitrine, en vol
        sfx('tech/servos/moteur_electrique_bras_01', 0.35, at=M, dur=0.5, fo=0.2)
        yield 22
        e = D.fx('s14_chiffres', 200, 'over', attach=M, off='core', size=4.0, txt='09:00')
        e['keep'] = True
        S.core(M, 1.0, 8)
        sfx('puissance/electricite/arc_electrique_01', 0.4, at=M)
        sfx('tech/lasers/bourdonnement_transfo_02', 0.3, dur=2.4, fo=0.8)
        yield max(20, n - 44)
        # F5 : le cadran de la tour devient le compte à rebours (Metallix au-dessus, les chiffres dans le torse)
        z5, hc5 = 8.0, 420.0
        cy5, r5 = horloge(z5, hc5, H * 0.60)
        M.y = 0.0
        au_dessus_du_cadran(cy5, z5, H * 0.60, r5)
        cut('F5 le cadran devient le compte à rebours', 0.0, cy5, z5, hc=hc5, duree=104, pousse=1.10)
        D.fx('s14_cadran', 120, 'under', on=16, txt='09:00', vue='cour')
        S.thrusters(M, 104, power=0.5)
        sfx('tech/notifications/cloche_bronze_01', 0.55, f=D.f + 16)
        sfx('ambiance/interieur/horloge_tic_tac_01', 0.3, f=D.f + 30, dur=2.6, fo=0.8)
        yield 104
        D.mark('fin')
        yield D.N

    D.run(main())
    return D


def construire():
    D = build(2400)
    fin = D.marks.get('fin', D.N)
    D = build(fin)
    # musique : première note (T_ATTAQUE) sur la fissure du ciel ; la montée (T_MONTEE) tombe sur la bannière si possible
    fc = D.kit.get('f_ciel', 1200); fb = D.kit.get('f_banniere', fc + 600)
    ofs = T_MONTEE - (fb - fc) / FPS
    mus = musique_s14(fc, ofs, D.N / FPS)
    kit.musique(D, mus, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.5, cles=[(0, -3), (fb - 20, -3), (fb, 0)],
                credit=CREDIT + f' (extrait depuis {ofs:.1f} s, entre à {fc / FPS:.1f} s de la scène)')
    D.kit['tl']['musique_cale'] = dict(f_ciel=fc, f_banniere=fb, extrait_s=round(ofs, 2), note='première note du passage sur la fissure '
                                       '(fondu court), montée du morceau sur la bannière')
    # mesures (pas de combat dans cette scène)
    tl = D.kit['tl']
    cuts = tl['coupes']
    tl['rythme'] = dict(duree_s=round(D.N / FPS, 2), coupes=len(cuts), coupes_par_min=round(len(cuts) / (D.N / FPS) * 60, 1),
                        contacts=len(tl['impacts']), contacts_par_s=0.0, combat='aucun (fiche : « Combat : — »)',
                        dialogue_s=round(sum(r['duree_images'] for r in tl['repliques']) / FPS, 1))
    return D


if __name__ == '__main__':
    kit.run(construire, NOM, fondu=(8, 14), titre='Scène 14 — Confirmer')
