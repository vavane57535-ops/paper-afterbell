"""s26 — « La véritable forme de Chronox » (battements #0–42) — FPE : Le Dernier Fondateur.
Chronox prend sa forme cristallisée (planche chronox2), le ciel s'assombrit, les interfaces affichent des erreurs ; Combat 10 :
il domine (Evan frappé avant de réagir, Ashura écarté, télékinésie d'Ink brisée, chaque geste d'Evan contré, projectiles vers
les membres bloqués de justesse) ; souvenir du Maître, « Gestion des rôles », RÔLE ATTRIBUÉ : FONDATEUR, cercle des défenseurs.

MUSIQUE de l'utilisateur depuis 0 s (temps de la scène = temps de la musique). De 0:28 à 0:43 on entend la VOIX de Chronox
dans la musique : pendant ces 15 s AUCUN sous-titre, AUCUNE réplique, AUCUNE petite voix — on l'anime seulement (il se moque,
il hurle à partir de 0:38,7, « MOUREZ » à 0:42,6) ; le combat part à 0:43 pile (1er impact = image 1290).

  python3 -I scenes2/s26_forme_cristal.py build | png [images…] | (rien = rendu complet -> out/film2/s26.mp4)
"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2, ui, gfx

NOM = 's26'
MUS = 'assets/music/film2/chronox_transformation.mp3'
LUM = 'orage'
MIX_MAX = 0.6            # le ciel noir strié d'erreurs ('rouge') fondu sur l'orage : sombre mais lisible
F_VOIX = 840             # 28,0 s : la voix de Chronox commence
F_CRI = 1160             # 38,7 s : il hurle
F_CALME = 1240           # 41,3 s : silence avant « MOUREZ »
F_MOUREZ = 1276          # 42,5 s
F_DISPARAIT = 1284       # il disparaît ; 1er impact visé : image 1290 (43,0 s)
TS = 1.1
X_GARDE = -40.0          # là où Evan protège les membres

KIT_EV = dict(
    coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort', 'coup_de_pied_haut'],
    coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], lanceur='uppercut_pied_montant', smash='coup_en_pique',
    garde=('garde_bloque', 2), touche=('touche_leger', 1), projete=('touche_lourd_assis', 1),
    a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court', course='sprint', saut='saute',
    chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne', derape=('derape', 3), charge='charge_poings_serres',
    essouffle=('epuise_a_genoux', 2), vitesse=30.0)
KIT_AS = dict(
    coups_sol=['coup_tranchant', 'coup_de_pied_haut', 'coup_de_pied_retourne'], coups_air=['coup_de_pied_haut'],
    lanceur='coup_de_pied_haut', smash='coup_de_pied_retourne', garde=('garde', 0), touche=('touche', 0), projete=('touche', 1),
    a_terre='a_terre_sur_le_dos', se_releve=('garde', 0), course='court', saut='saute', chute='tombe', atterrit='atterrit',
    derape=('freine', 2), charge='charge_poings_serres', essouffle='garde_basse_apres_releve', scheme='red')
KIT_CH2 = dict(
    coups_sol=['coup_de_poing', 'coup_de_poing_2', 'coup_court', 'griffe', 'griffe_lourde', 'griffe_ronde', 'coup_de_pied',
               'coup_de_pied_haut', 'coup_de_pied_tournant'],
    coups_air=['griffe', 'coup_de_pied', 'coup_de_poing'], lanceur='uppercut_griffe', smash='griffe_lourde',
    garde='bras_croises', touche=('touche', 0), projete=('projete', 1), a_terre='a_terre', se_releve='atterrit_accroupi',
    course='dash', saut='saute', chute='tombe', atterrit='atterrit', derape=('idle_combat', 0), charge='charge',
    rayon=('tir_rayon_noir', 1), essouffle='bras_croises', vol='dash_vol', vole=True, vitesse=40.0, scheme='purple')
ERREURS = (('Connexion au serveur instable', 'hg'), ('Permissions illisibles', 'hd'), ('Synchronisation impossible', 'bas'))


# ---------------------------------------------------------------------- sous-titre en ITALIQUE (voix intérieure, #11)
# Pas de police italique dans assets/fonts : même mise en page que ui.subtitle, chaque ligne penchée par cisaillement.
# Le paramètre `italique` passe par F.L(…, italique=1) -> p du sous-titre ; sans ce module (autre processus), ui.subtitle
# l'ignore et le texte reste droit (aucune erreur possible).
_SOUS_TITRE = getattr(ui.UI['subtitle'], 'base', ui.UI['subtitle'])


def _sous_titre_s26(dst, f, p):
    if not p.get('italique'): return _SOUS_TITRE(dst, f, p)
    W, H = gfx.W, gfx.H
    who = p['who']
    name, fill, stroke_col = ui.SUB.get(who, (who.capitalize(), '#ffffff', '#000000'))
    name = p.get('name', name); fill = p.get('fill', fill); stroke_col = p.get('stroke_fill', stroke_col)
    txt = f'{name}: {p["text"]}' if name else p['text']
    fname = p.get('font', ui.SUB_STYLE['font'])
    lines, size, stroke, pitch, yc = ui.subtitle_layout(txt, p.get('pos', 'bas'), p.get('size'), p.get('cap'), fname, p.get('maxw'))
    if p.get('yc') is not None: yc = float(p['yc'])
    capp = size * ui.cap_ratio(fname)
    base0 = yc - (capp + (len(lines) - 1) * pitch) / 2 + capp
    lb = ui.CTX.get('letterbox', 0.0)
    low = base0 + (len(lines) - 1) * pitch + size * 0.21 + stroke
    if low > H - max(24.0, H * 0.105 * lb + 16): base0 -= low - (H - max(24.0, H * 0.105 * lb + 16))
    high = base0 - capp - stroke - size * 0.05
    if high < max(24.0, H * 0.105 * lb + 16): base0 += max(24.0, H * 0.105 * lb + 16) - high
    fo = ui.font(fname, size)
    ascent = fo.getmetrics()[0]
    xc = p.get('x', W / 2); mw = ui.SUB_STYLE['maxw']; k = 0.2           # penche de 0,2 (≈ 11°), autour de la ligne de base
    for i, ln in enumerate(lines):
        pm = ui.text_pm(ln, fname, size, fill, stroke, stroke_col)
        yb = 4 - fo.getbbox(ln, stroke_width=stroke)[1] + ascent
        y_top = base0 + i * pitch - yb
        x = min(max(xc - pm.shape[1] / 2, (W - mw) / 2 - 4), (W + mw) / 2 + 4 - pm.shape[1] - k * yb)
        gfx.warp_pm(dst, pm, np.array([[1.0, -k, x + k * yb], [0.0, 1.0, y_top], [0.0, 0.0, 1.0]]), opacity=0.94, k=1)


_sous_titre_s26.base = _SOUS_TITRE
ui.UI['subtitle'] = _sous_titre_s26


def build(duree=128.0):
    D, S = kit.scene(duree, vue='r2:cour:ruine', lumiere=LUM)
    F = film2.Film(D, 26)
    # souvenir (#14-15) : ajoutés d'abord, sous un autre nom
    MA = S.add('maitre', x=-9000, face=-1, name='maitre_souvenir', visible=False); MA.pose('enseigne_main_levee')
    EM = S.add('evan2', x=-9000, face=1, name='evan_souvenir', visible=False); EM.pose('tete_baissee')
    F.lie('Le Maître', MA)
    CH = F.acteur('Chronox', 260, face=-1, pose='bras_croises')
    EV = F.acteur('Evan', -60, face=1, pose='neutre_profil')
    AS = F.acteur('Ashura', -135, face=1, pose='neutre')
    LU = F.acteur('Luna', -200, face=1, d=14, pose='neutre_bras_croises')
    ER = F.acteur('Erzo', -262, face=1, d=24, pose='serieux_3_4')
    IK = F.acteur('Ink', -322, face=1, d=8, pose='neutre')
    HN = F.acteur('Hanane', -378, face=1, d=26, pose='neutre_poings_sur_hanches')
    EV.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    EV.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    etat = dict(mix=0.0, transfo=True)
    aur = {}
    CINQ = (AS, LU, ER, IK, HN)

    def main():
        kit.sfx(D, 'ambiance/vent/vent_fort_arbres_01', 0.22, dur=duree, fi=0.4, fo=0.6)
        C = combat2.Combat(D, S, CH, EV, AS, bornes=(-2400.0, 2400.0))
        C.regle(EV, **KIT_EV); C.regle(AS, **KIT_AS); C.inscrit(IK)
        C.camera(False)
        var = decor2.variante('cour', 'rouge', 'ruine')

        # ------------------------------------------------------------------ outils de la scène
        def ciel(u):
            etat['mix'] = float(u)
            D.bg = dict(D.bg); D.bg['mix'] = (var, float(u))

        def aura_on(A, coul, it=0.85, k=1.6, sombre=False, devant=True):
            h = A.sh.stand_h * k
            es = [D.fx('r_aura', 99999, 'under', attach=A, h=h, l=h * 0.4, couleur=coul, sombre=sombre, intensite=it,
                       eclairs=1 if sombre else 0)]
            if devant:
                es.append(D.fx('r_aura', 99999, 'over', attach=A, h=h, l=h * 0.4, couleur=coul, sombre=sombre, devant=1.0,
                               intensite=it * 0.6, etincelles=0))
            aur[A] = es

        def aura_set(A, it, k=None):
            for e, q in zip(aur.get(A, []), (1.0, 0.6)):
                if k is None: D.fx_set(e, intensite=it * q)
                else: D.fx_set(e, intensite=it * q, h=A.sh.stand_h * k, l=A.sh.stand_h * k * 0.42)

        def aura_off(A, fondu=20):
            for e in aur.pop(A, []): D.stop_fx(e, fondu)

        def file(A, x, y=None, v=44.0, vers=None, pose=None):
            """A file à toute vitesse (course au sol, vol en l'air) jusqu'en (x, y) : traînée, poussière"""
            S.halt(A)
            y = C.sol if y is None else y
            haut = y > C.sol + 14 or A.y > C.sol + 14
            n = max(2, int(math.hypot(x - A.x, y - A.y) / v))
            if abs(x - A.x) > 2: A.face = 1 if x > A.x else -1
            A.rot = 0.0
            if haut: C._joue(A, 'fly', fps=24, air=True)
            else: C._joue(A, 'run', fps=26, loop='loop', air=False)
            A.trail_n = 5; A.trail_alpha = 0.45; A.trail_step = 1
            C.son('dash', 0.5, at=A)
            if not haut: C.effet('poussiere', A.x, C.sol, 0.5, sens=-A.face)
            x0, y0 = A.x, A.y
            for i in range(1, n + 1):
                A.x = x0 + (x - x0) * i / n; A.y = y0 + (y - y0) * i / n
                yield 1
            A.trail_n = 0
            if vers is not None: A.look(vers)
            if pose: A.pose(pose)
            else: C._pose(A, 'fly' if haut else 'guard', air=haut)

        def court(A, x, anim, v=24.0, d=None, pose=None, vers=None):
            """un membre court jusqu'en x (et à la profondeur d)"""
            n = max(2, int(abs(x - A.x) / v))
            A.face = 1 if x > A.x else -1
            A.play(anim, fps=18, loop='loop')
            x0, d0 = A.x, A.d
            for i in range(1, n + 1):
                u = i / float(n)
                A.x = x0 + (x - x0) * u
                if d is not None: A.d = d0 + (d - d0) * u
                if i % 4 == 1: C.effet('poussiere', A.x - A.face * 6, C.sol, 0.25, sens=-A.face)
                yield 1
            if vers is not None: A.look(vers)
            if pose: A.pose(pose)

        def parle(A, anim, fin, pas=7, ordre=(0, 1, 2, 1)):
            """Chronox parle (sa voix est dans la musique) : on change d'image au rythme de la parole, sans sous-titre"""
            k = 0
            while D.f < fin:
                A.pose(anim, ordre[k % len(ordre)]); k += 1
                yield max(1, min(pas, fin - D.f))

        def joue_suite(A, suite, fin):
            """suite d'images fixes [(anim ou [ids], n° d'image, durée), …] répétée jusqu'à l'image `fin` (parole, rire)"""
            k = 0
            while D.f < fin:
                spec, i, n = suite[k % len(suite)]; k += 1
                A.pose(spec, i)
                yield max(1, min(n, fin - D.f))

        def L(i, lent=1.0, **kw):
            """F.L(i) + lisibilité en gros plan : le texte y tombe souvent sur le corps du perso cadré, donc le voile clair
            d'un texte foncé passe AU-DESSUS des persos, et un texte clair reçoit un voile sombre léger ;
            lent : durée d'affichage × lent (répliques courtes)"""
            g = F.L(i, **kw)
            while True:
                t = kit.TEMPO_DIALOGUE; kit.TEMPO_DIALOGUE = t * lent
                try: n = next(g)
                except StopIteration: return
                finally: kit.TEMPO_DIALOGUE = t
                if D.kit['plan'] in ('gros', 'champ'):
                    v = D.kit.get('voile')
                    u = next((u for u in reversed(D.uis) if u['kind'] == 'subtitle' and u['t0'] == D.f), None)
                    if v is not None and v['t0'] == D.f: v['layer'] = 'over'
                    elif u is not None:
                        q = u['p']
                        e = kit._voile(D, q['who'], q['text'], q.get('pos', 'bas'), q.get('x'), q.get('maxw'), D.f, u['dur'], 0.4)
                        e['layer'] = 'over'; e['p'] = dict(e['p'], color=(22, 8, 16))
                yield n

        def bornes_cartons(i):
            b = F.bat(i); nom = ui.SUB.get(film2.PERSO[film2._cle(b['qui'])][0], (b['qui'],))[0]
            t = 0; out = []
            for k, c in enumerate(film2.cartons(nom, b['x'])):
                t += film2.duree_carton(c, k == 0) + int(kit.PAUSE_DIALOGUE); out.append(t)
            return out

        def transfo():
            """pendant la transformation : fumée noire, cristaux qui percent le sol, arcs, secousses, ciel qui s'assombrit"""
            k = 0
            while etat['transfo']:
                u = min(1.0, max(0.0, (D.f - 200) / 350.0))
                ciel(MIX_MAX * min(1.0, max(0.0, (D.f - 300) / 250.0)))
                if k % 7 == 0:
                    D.fx('r_ombre', 40, 'under', mode='fumee', x=CH.x + 16 * math.sin(k), y=C.sol + 2, n=4, taille=4.5 + 3 * u,
                         montee=0.3, alpha=0.5)
                if k % 11 == 3:
                    cote = 1 if (k // 11) % 2 else -1
                    D.fx('r_cristal', 80, 'over', mode='pousse', x=CH.x + cote * (26 + 9 * (k // 11)), y=C.sol, n=3, h=8 + 22 * u, l=9)
                if k % 8 == 5:
                    D.fx('r_eclair', 8, 'over', attach=CH, off=(0.0, CH.mid), r=18 + 22 * u, n=3 + int(3 * u), couleur='violet')
                    D.cam.shake(1.5 + 4.0 * u, 5)
                    combat2._decor(D, 'choc', CH.x, C.sol, 0.2 + 0.4 * u)
                aura_set(CH, 0.6 + 0.6 * u, 1.5 + 0.9 * u)
                k += 1
                yield 2

        def cri():
            """38,7–41,3 s : il hurle — ondes, arcs, débris, cristaux, le cadre tremble"""
            k = 0
            while D.f < F_CALME:
                u = (D.f - F_CRI) / float(F_CALME - F_CRI)
                D.cam.shake(5.0 + 5.0 * u, 4)
                if k % 3 == 0:
                    D.fx('r_onde', 16, 'under', x=CH.x, y=CH.y + CH.mid, r=200 + 160 * u, force=0.8, couleur='violet')
                    D.fx('r_eclair', 8, 'over', attach=CH, off=(0.0, CH.mid), r=42, n=5, couleur='violet')
                    combat2._decor(D, 'choc', CH.x, C.sol, 0.6)
                if k % 4 == 1: C.effet('debris', CH.x + 60 * math.sin(k), C.sol + 2, 0.6)
                if k % 5 == 2: D.fx('r_cristal', 70, 'over', mode='pousse', x=CH.x - 44 - 30 * (k // 5), y=C.sol, n=3, h=22 + 2 * k, l=13)
                k += 1
                yield 4

        def projectile(k):
            """#12 : une sphère sombre file vers les membres ; Evan, en garde, l'arrête de justesse"""
            ox, oy = C._bouche(CH)
            d = -1 if EV.x < ox else 1
            e = D.fx('r_boule', 400, 'over', x=ox, y=oy, r=6.5, couleur='sombre', sombre=True, eclairs=1)
            C.son('whoosh2', 0.6, at=CH)
            x, y = ox, oy; ty = 18.0 + 5.0 * k
            for _ in range(240):
                x += d * 15.0; y += (ty - y) * 0.2
                D.fx_set(e, x=x, y=y)
                if abs(x - EV.x) < 70 and EV.task is None or (EV.task is not None and not EV.task.alive and abs(x - EV.x) < 70):
                    EV.look(CH); C._pose(EV, 'guard', air=False)
                if (x - (EV.x - d * 13)) * d >= 0: break
                yield 1
            D.stop_fx(e, 0)
            C.effet('choc', x, y, 0.8, 'purple', 0.0 if d > 0 else 180.0)
            C.effet('etincelles', x, y, 0.7, 'white', 0.0 if d > 0 else 180.0)
            D.fx('r_explosion', 22, 'over', x=x, y=y, r=17, force=0.5, couleur='violet', debris=0)
            C.son('garde_l', 0.9, at=x); C.son('explosion1', 0.6, at=x)
            C.rig.coup(d, 0.0, 0.45)
            EV.look(CH); C._pose(EV, 'guard', air=False)
            S.act(EV, C._r_recul(EV, d, 17, 6, poussiere=True))

        # ================================================================== #0-5 : la transformation (0–28 s)
        aura_on(CH, 'sombre', 0.45, 1.5, sombre=True)
        kit.gros_plan(D, CH, taille=1.0)
        for i in range(6):                                                           # #0 : il commence à rire doucement
            CH.pose('rire', i % 2)
            yield 6
        yield from L(1, pose='bras_croises', apres='bras_croises')                 # « Vous avez compris… Félicitations. »
        # #2 : son corps se déforme ; #3 : le ciel s'assombrit, les interfaces affichent des erreurs
        kit.plan_large(D, CH.x - 30, z=4.4)
        CH.play('charge_tension', fps=6, loop='once')
        C.son('grondement', 0.45, at=CH, dur=13.0, fi=1.0, fo=1.5)
        kit.sfx(D, 'puissance/charge/montee_puissance_07', 0.45, at=CH, dur=6.0, fo=1.0)
        kit.maintenant(D, transfo())
        D.mark('m_transfo')
        yield from C.jusqua(300)
        kit.gros_plan(D, CH, taille=0.85, cote=0.5)
        D.flash(4, color=(200, 150, 255), alpha=0.5)
        C.devient(CH, 'chronox2', **KIT_CH2); CH.look(EV)
        CH.play('transformation', fps=24 * 30.0 / 250.0, loop='once')                # 24 images étalées sur ~8 s
        yield from C.jusqua(555)
        etat['transfo'] = False
        ciel(MIX_MAX)
        kit.plan_large(D, CH.x - 60, z=4.0)
        D.flash(6, color=(210, 170, 255), alpha=0.8)
        x, y = CH.x, CH.y + CH.mid
        D.fx('r_onde', 24, 'under', x=x, y=y, r=380, force=1.0, couleur='violet')
        D.fx('r_onde', 20, 'under', x=x, y=C.sol, r=320, plat=0.26, force=1.0)
        D.fx('r_cristal', 90, 'over', mode='pousse', x=x - 66, y=C.sol, n=6, h=38, l=26)
        D.fx('r_cristal', 90, 'over', mode='pousse', x=x + 66, y=C.sol, n=6, h=38, l=26)
        D.fx('r_cristal', 40, 'over', mode='eclats', x=x, y=y, n=18, force=7.0, dir=90, ouverture=360, taille=2.6, sol=C.sol)
        C.son('explosion2', 0.7, at=x); C.son('souffle', 0.8, at=x); kit.sfx(D, 'puissance/verre/verre_brise_05', 0.5, at=x)
        combat2._decor(D, 'choc', x, y, 1.0)
        CH.pose('bras_ouverts')
        aura_set(CH, 1.2, 2.4)
        D.mark('m_cristal')
        yield 12
        for k, (txt, pos) in enumerate(ERREURS):                                     # les interfaces Discord affichent des erreurs
            F.info('ERREUR', txt, style='alerte', pos=pos, dur=84 - 14 * k)
            kit.sfx(D, 'tech/glitch/interference_hf_%02d' % (k + 1), 0.4, dur=0.6, fo=0.2)
            yield 14
        yield from C.jusqua(650)
        LU.pose('surprise_de_face'); ER.pose('neutre_garde_profil'); IK.pose('pret_au_combat'); HN.pose('genoux_flechis')
        AS.pose('garde_prete'); EV.pose('surprise')
        kit.plan_groupe(D, EV, AS, LU, ER, IK, HN)
        yield from C.jusqua(712)
        EV.pose('garde')                                                             # #4 : Evan se remet en garde
        kit.gros_plan(D, EV)
        yield from C.jusqua(765)
        yield from L(5, pose='garde')                                              # « Oh, merde... »
        CH.pose('neutre')
        kit.gros_plan(D, CH, taille=1.0)
        yield from C.jusqua(F_VOIX)

        # ================================================================== 28–43 s : Chronox parle (AUCUN sous-titre)
        D.mark('m_voix')
        # 28,0–34,0 s : il se moque — gestes de discours (bras bas / griffes / bras ouverts) au rythme de sa voix, coupés de
        # petits rires (tête rejetée en arrière, secoué), un doigt pointé sur « vous n'avez aucune chance », grand rire 33,0 s
        RIT = [('rire', 0, 4), ('bras_ouverts', 0, 4), (['r31_1'], 0, 4), ('bras_ouverts', 0, 3)]
        PAR = [('parle', 0, 7), ('parle', 1, 9), ('parle', 2, 8), ('parle', 1, 6), ('parle', 2, 10), ('parle', 0, 6)]
        kit.maintenant(D, joue_suite(CH, PAR, 888))
        yield from C.jusqua(888)
        kit.maintenant(D, joue_suite(CH, RIT, 906))                                  # 29,6 s : petit rire moqueur
        yield from C.jusqua(906)
        kit.maintenant(D, joue_suite(CH, PAR[2:] + PAR[:2], 930))
        yield from C.jusqua(930)
        kit.champ(D, CH, EV)
        kit.maintenant(D, joue_suite(CH, PAR, 952))
        yield from C.jusqua(952)
        CH.pose('pointe_du_doigt')                                                   # 31,7 s : il les pointe du doigt
        yield from C.jusqua(972)
        kit.maintenant(D, joue_suite(CH, PAR[1:], 990))
        yield from C.jusqua(990)
        kit.maintenant(D, joue_suite(CH, RIT, 1020))                                 # 33,0–34,0 s : il éclate de rire
        yield from C.jusqua(1020)
        kit.gros_plan(D, CH, taille=1.05, tete=0.17)                                 # 34,0–37,0 s : plus fort, il s'élève
        kit.maintenant(D, joue_suite(CH, [('parle_vol', 0, 7), ('parle_vol', 1, 8), ('parle_vol', 2, 9), ('parle_vol', 1, 6)], 1112))
        kit.maintenant(D, D.move(CH, dy=28.0, dur=70, e='io'))
        D.cam.to(70, 'io', cy=D.cam.cy + 28.0)                                       # la caméra monte avec lui : visage dans l'image
        aura_set(CH, 1.35, 2.6)
        yield from C.jusqua(1112)
        CH.pose('flotte_neutre')
        kit.plan_groupe(D, EV, AS, LU, ER)                                           # ceux qui l'écoutent
        yield from C.jusqua(F_CRI)
        D.mark('m_cri')
        kit.gros_plan(D, CH, taille=1.1)                                             # 38,7 s : « BIEN AU-DESSUS » — il hurle
        D.flash(5, color=(210, 170, 255), alpha=0.7)
        aura_set(CH, 1.5, 3.2)
        C.son('souffle', 0.35, at=CH); C.son('grondement', 0.3, at=CH, dur=2.8, fo=0.5)
        kit.maintenant(D, parle(CH, 'cri_pouvoir_vol', F_CALME, pas=4, ordre=(0, 1, 2, 3, 2, 3, 2, 3)))
        kit.maintenant(D, cri())
        yield from C.jusqua(1196)
        kit.plan_large(D, (CH.x + EV.x) / 2.0, z=3.5)                                # le souffle repousse tout le monde
        EV.pose('garde'); AS.pose('garde')
        kit.maintenant(D, D.move(EV, dx=-30.0, dur=14, e='out3')); kit.maintenant(D, D.move(AS, dx=-24.0, dur=14, e='out3'))
        C.effet('poussiere', EV.x, C.sol, 0.7, sens=-1); C.effet('poussiere', AS.x, C.sol, 0.6, sens=-1)
        yield from C.jusqua(F_CALME)
        CH.pose('regarde_de_haut')                                                   # 41,3 s : le calme
        aura_set(CH, 1.1, 2.4)
        kit.gros_plan(D, CH, taille=1.0)
        yield from C.jusqua(F_MOUREZ)
        CH.pose('colere')                                                            # 42,6 s : « MOUREZ »
        kit.gros_plan(D, CH, taille=1.35, douce=False)
        yield from C.jusqua(F_DISPARAIT)

        # ================================================================== COMBAT 10 (à partir de 43,0 s)
        D.ts = TS
        EV.pose('garde'); EV.look(CH)
        C.sujets(CH, EV, meneur=CH); C.camera(True, coupe=True); C.reprise()
        # #6 : Chronox disparaît ; Evan reçoit un coup avant de pouvoir réagir ; il est projeté contre le sol
        yield from C.teleport(CH, devant=EV, y=C.sol)
        yield from C.lanceur(CH, EV, pw=4)
        D.mark('m_impact1')
        yield from C.smash(CH, EV, pw=5, ralenti='fort', releve=False)
        # #7 : Ashura intervient, Chronox l'écarte aussitôt
        C.sujets(CH, AS, EV, meneur=AS)
        yield from C.ruee(AS, CH, 'coup_tranchant', pw=3, res='block')
        yield from C.esquive(CH, AS, 'coup_de_pied_haut', sens='dos')
        yield from C.projection(CH, AS, 'coup_de_pied_tournant', pw=4, vx=32.0, ralenti=None)
        yield from C.attendre(AS, maxi=16)
        # … Ink utilise sa télékinésie, qui se brise au contact de l'aura du hacker
        C.sujets(CH, IK, meneur=CH)
        IK.look(CH); IK.pose('main_tendue_psychokinese')
        S.halt(CH); CH.look(IK); C._pose(CH, 'guard', air=False)
        tk = [D.fx('r_aura', 60, 'over', attach=CH, h=CH.sh.stand_h * 1.45, l=CH.sh.stand_h * 0.6, couleur='cyan', intensite=1.0,
                   devant=1.0, etincelles=0),
              D.fx('r_eclair', 16, 'over', x=IK.x + IK.face * 14, y=IK.y + 30, x2=CH.x, y2=CH.y + CH.mid, couleur='cyan')]
        C.son('aura', 0.5, at=CH, dur=0.7, fo=0.2)
        D.mark('m_ink')
        yield 14
        for e in tk: D.stop_fx(e, 0)
        x, y = CH.x, CH.y + CH.mid
        D.fx('r_cristal', 36, 'over', mode='eclats', x=x, y=y, n=16, force=6.0, dir=90, ouverture=360, taille=2.4, sol=C.sol)
        D.fx('r_onde', 14, 'under', x=x, y=y, r=130, force=0.8, couleur='violet')
        D.flash(3, color=(170, 240, 255), alpha=0.45)
        kit.sfx(D, 'puissance/verre/verre_brise_03', 0.8, at=CH)
        C.rig.coup(-1, 0.0, 0.5)
        IK.pose('genou_a_terre')
        kit.maintenant(D, D.move(IK, dx=-34.0 * IK.face, dur=9, e='out3'))
        C.effet('poussiere', IK.x, C.sol, 0.5, sens=-IK.face)
        yield 8
        # #8 : Evan se relève ; toujours aussi rapide, mais Chronox anticipe et contre chacun de ses gestes
        C.sujets(CH, EV, meneur=EV)
        yield from C.releve(EV)
        yield from C.ruee(EV, CH, 'coup_de_pied', pw=3, res='block')
        yield from C.esquive(CH, EV, 'coup_de_poing_2', sens='dos')
        yield from C.contre(CH, EV, 'griffe', pw=3)
        yield from file(EV, CH.x + (150 if EV.x < CH.x else -150), vers=CH)          # il le contourne à toute vitesse…
        yield from C.frappe(EV, CH, 'crochet_trainee', pw=3, res='block')            # … déjà paré, bras croisés
        yield from C.frappe(CH, EV, 'coup_de_pied_tournant', pw=3)
        # l'échange s'emballe (≈ 6 s, sans ralenti) : Evan accélère encore, Chronox suit et répond à chaque geste (contres en miroir)
        D.mark('m_echange')
        yield from C.attendre(EV, maxi=16)
        yield from C.teleport(CH, x=max(CH.x, EV.x) + 200.0, y=C.sol)                # il reprend ses distances (loin des membres)
        d = 1 if CH.x > EV.x else -1
        yield from C.saut(EV, x=CH.x - d * 46, y=CH.y + 44, h=14.0, dur=9, boule=True, atterrit=False)   # homing attack…
        yield from C.frappe(EV, CH, 'homing_attack', pw=2, res='block', vite=1.35, recup=1, glisse=9999.0)  # … parée, bras croisés
        yield from C.saut(EV, x=EV.x - d * 58, y=C.sol, h=22.0, dur=10, boule=True)                       # il rebondit en arrière
        yield from C.esquive(EV, CH, 'griffe_ronde', sens='arriere')                 # Evan évite la griffe…
        yield from C.contre(EV, CH, 'coup_de_pied_haut', pw=2, res='block')           # … riposte : parée
        yield from C.esquive(CH, EV, 'coup_de_poing_fort', sens='arriere')           # Chronox recule d'un bond…
        yield from C.contre(CH, EV, 'coup_court', pw=2, res='block')                  # … revient aussitôt : Evan pare de justesse
        for k, mv in enumerate(('coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'coup_de_pied_haut', 'crochet_trainee')):
            yield from C.frappe(EV, CH, mv, pw=1, res='block', vite=1.3 + 0.18 * k, recup=1, pousse=4.0)   # de plus en plus vite : tout paré
        yield from C.esquive(CH, EV, 'coup_de_poing_fort', sens='arriere')
        for k, mv in enumerate(('coup_de_pied', 'coup_de_poing_fort')):              # il le contourne encore plus vite (vers la droite,
            yield from file(EV, CH.x + 170.0, v=56.0, vers=CH)                       # loin des membres)…
            yield from C.teleport(CH, devant=EV, ecart=42)                           # … Chronox est déjà devant lui
            yield from C.frappe(EV, CH, mv, pw=2, res='block', vite=1.5, recup=1)
        yield from C.esquive(EV, CH, 'coup_de_pied_tournant', sens='dos')            # Evan passe dans SON dos…
        yield from C.contre(EV, CH, 'crochet_trainee', pw=2, res='block')             # … paré quand même
        yield from C.rafale(EV, CH, dur=84, fin='B')
        D.mark('m_rafale')
        yield from C.esquive(CH, EV, 'coup_de_pied_haut', sens='arriere')
        yield from C.contre(CH, EV, 'coup_de_pied_haut', pw=4, reaction=dict(kind='haut', hauteur=110.0, flotte=24))
        yield from C.rejoint(CH, EV)
        yield from C.combo_aerien(CH, EV, coups=['griffe', 'coup_de_pied', 'coup_de_poing'])
        # #9 : Evan est forcé de reculer (renvoyé vers les siens)
        if CH.x < EV.x + 20: yield from C.teleport(CH, x=EV.x + 46, y=EV.y)
        dist = max(120.0, EV.x - X_GARDE)
        yield from C.projection(CH, EV, 'coup_de_pied', pw=4, vx=min(40.0, max(9.0, dist / 30.0)), ralenti=None, fin='pieds')
        yield from C.attendre(EV, maxi=110)
        yield from C.retombe(CH)
        # #10-11 : il mesure l'énergie de son adversaire : environ deux fois la sienne
        D.ts = 1.0
        yield from C.epuise(EV, CH, dur=8)
        C.camera(False)
        D.mark('m_pause')
        EV.pose('blesse_debout'); EV.look(CH)
        aura_on(EV, 'bleu', 0.7, 1.4)
        aura_set(CH, 1.4, 2.9)
        kit.gros_plan(D, EV, taille=0.9)
        yield 22
        kit.plan_large(D, CH.x, z=4.2)
        yield 30
        yield from L(11, cadre='gros', pose='blesse_debout', italique=1)                       # [dans sa tête] « … Je gagnerai jamais comme ça. »
        aura_off(EV, 12)
        # #12 : Chronox lance plusieurs projectiles vers les membres ; Evan les bloque de justesse
        D.ts = TS
        C.sujets(CH, EV, meneur=CH); C.camera(True, coupe=True); C.reprise()
        yield from C.teleport(AS, x=-135.0, y=C.sol)                                 # Ashura revient près des siens (Chaos Control)
        AS.look(CH); AS.pose('garde_prete')
        S.halt(CH); CH.look(LU)
        D.mark('m_tirs')
        tirs = []
        for k in range(3):
            CH.play('tir_sphere_sombre', fps=20, loop='once')
            yield 5
            tirs.append(D.go(projectile(k), 'fx'))
            if k == 0:
                S.act(EV, file(EV, max(EV.x, 10.0) + 30.0, vers=CH))                # Evan s'interpose
                C.rig.meneur = EV
            yield 8
        yield from D.join(*tirs)
        yield from C.attendre(EV, maxi=30)
        C._pose(CH, 'guard', air=False)

        # ================================================================== #13-42
        D.ts = 1.0
        yield from C.epuise(EV, dur=6, pose=False)
        C.camera(False)
        D.mark('m_fin_combat')
        EV.pose('regarde_par_dessus_epaule')                                         # #13 : il regarde les autres…
        kit.gros_plan(D, EV)
        yield 26
        kit.plan_groupe(D, AS, LU, ER, IK, HN)
        yield 28
        EV.pose('neutre_profil'); EV.look(CH)
        kit.gros_plan(D, EV)                                                         # … puis son interface de propriétaire
        F.info('Evan', 'Propriétaire du serveur', style='role', pos='hd', dur=40)
        kit.sfx(D, 'tech/clavier/bouton_interface_01', 0.6)
        yield 40
        # #14-15 : flashback du Maître
        D.flash(7, alpha=0.9)
        vis = [a for a in D.actors if a.visible]
        for a in vis: a.visible = False
        aura_set(CH, 0.0)
        decor2.pose(D, 'memoire', lumiere='noir')
        EM.warp(-30.0, 0.0); MA.warp(32.0, 0.0); EM.visible = MA.visible = True; EM.look(MA); MA.look(EM)
        kit.plan_a_deux(D, EM, MA)
        D.mark('m_maitre')
        yield 16
        def plans15():
            b = bornes_cartons(15)
            if len(b) >= 2:
                yield b[0]
                kit.plan_a_deux(D, EM, MA)
        kit.maintenant(D, plans15())
        kit.gros_plan(D, MA, taille=0.9)                                             # barbe au-dessus des sous-titres
        yield from L(15, pose='enseigne_main_levee')                 # « Tu veux devenir suffisamment fort… »
        D.flash(7, alpha=0.9)
        EM.visible = MA.visible = False
        decor2.pose(D, 'cour', lumiere=LUM, etat='ruine'); ciel(0.4)
        for a in vis: a.visible = True
        aura_set(CH, 1.4, 2.9)
        # #16-18 : Evan ouvre son interface — Gestion des rôles — il sélectionne les défenseurs
        EV.pose('index_en_l_air')
        kit.gros_plan(D, EV)
        F.info(F.texte(17).rstrip('.'), 'Ashura · Luna · Erzo · Ink · Hanane', style='role', pos='hd', dur=84)
        D.mark('m_roles')
        for k in range(5):
            kit.sfx(D, 'tech/clavier/bouton_interface_%02d' % (k + 2), 0.6)
            yield 13
        yield 20
        ER.look(EV)
        yield from L(19, cadre='gros', pose='parle_bouche_ouverte', apres='serieux_3_4')   # « Qu'est-ce que tu fais ? »
        # #20-22 : la notification au-dessus de chacun ; leurs auras augmentent brutalement
        IK.pose('neutre'); AS.pose('neutre'); LU.pose('neutre_bras_croises'); HN.pose('neutre_poings_sur_hanches')
        kit.plan_groupe(D, AS, LU, ER, IK, HN)
        n21 = F.carte(21, style='role', pos='haut')                                  # « RÔLE ATTRIBUÉ : FONDATEUR. »
        kit.sfx(D, 'tech/notifications/ding_metallophone_01', 0.8)
        for a in CINQ:
            D.fx('r_lueur', 46, 'over', x=a.x, y=a.y + a.sh.stand_h + 12, r=9, couleur='or', intensite=1.0, sol=False)
        D.mark('m_role')
        yield 34
        for a, coul, pose in ((AS, 'rouge', 'poings_serres'), (LU, 'feu', 'surprise_de_face'), (ER, 'orange', 'poings_entrechoques_fixe'),
                              (IK, 'cyan', 'mains_ouvertes'), (HN, 'vert', 'cri_de_puissance')):
            aura_on(a, coul, 1.1, 1.9, devant=False)
            a.pose(pose)
            D.fx('r_onde', 16, 'under', x=a.x, y=C.sol, r=70, plat=0.26, force=0.8)
            C.effet('poussiere', a.x, C.sol, 0.6, sens=0)
        D.cam.shake(8.0, 12)
        C.son('aura', 0.7, at=LU, dur=1.6, fo=0.6); C.son('souffle', 0.7, at=LU); C.son('explosion1', 0.5, at=LU)
        combat2._decor(D, 'choc', LU.x, C.sol, 0.7)
        yield max(1, n21 - 34)
        for a in CINQ: aura_set(a, 0.75)
        yield from L(23, cadre='gros', pos='cri', pose='parle_bouche_ouverte', apres='poings_entrechoques_fixe', pause=16)   # « HEIN ?! »
        yield from L(24, cadre='gros', pose='surprise_de_face', lent=1.3, pause=16)                    # « Evan ?! »
        EV.pose('neutre_profil'); EV.look(LU)
        yield from L(25, cadre='gros', pose='neutre_profil')                       # « Je vous donne toutes les permissions. »
        kit.champ(D, ER, EV)
        yield from L(26, pose='parle_bouche_ouverte', apres='serieux_3_4', pause=16)         # « T'es malade ?! »
        yield from L(27, cadre='gros', geste='haussement_epaules', apres='neutre_profil', lent=1.3)   # « Probablement. »
        EV.look(CH)                                                                  # #28 : Evan regarde Chronox
        CH.pose('flotte_bras_croises')
        kit.gros_plan(D, CH)
        yield 26
        yield from L(29, cadre='gros', pose='neutre_profil')                       # « Vous allez devoir le retenir. »
        yield from L(30, cadre='gros', pose='hesite_main_levee', apres='neutre')   # « Et toi ? »
        EV.look(LU)
        yield from L(31, cadre='gros', pose='index_en_l_air', apres='neutre_profil')   # « J'ai un plan. »
        kit.champ(D, ER, EV)
        yield from L(32, pose='main_a_la_joue_dubitatif', apres='serieux_3_4', pause=16)     # « Ton dernier plan, c'était quoi déjà ? »
        yield from L(33, cadre='gros', pose='neutre_profil', lent=1.3)                       # « Erzo. »
        yield 18                                                                     # #34 : il le regarde sérieusement
        yield from L(35, pose='neutre_profil')                                     # « Fais-moi confiance. »
        ER.pose('tete_baissee_triste')                                               # #36 : Erzo hésite, puis serre les poings
        kit.gros_plan(D, ER)
        yield 22
        ER.play('poings_entrechoques', loop='once'); C.son('coup2', 0.5, at=ER)
        yield 14
        yield from L(37, pose='poings_entrechoques_fixe')                          # « T'as intérêt à revenir. »
        yield from L(38, cadre='gros', pose='pouce_leve')                          # « Compte sur moi. »
        # #39 : Evan disparaît en direction de l'école
        kit.plan_large(D, EV.x + 20, z=4.0)
        D.mark('m_depart')
        EV.face = 1 if EV.x < 0 else -1
        EV.play('sprint', fps=26, loop='loop')
        EV.trail_n = 5; EV.trail_alpha = 0.45; EV.trail_step = 1
        C.son('dash', 0.8, at=EV); C.effet('poussiere', EV.x, C.sol, 0.9, sens=0)
        x0 = EV.x
        for i in range(1, 23):
            u = i / 22.0
            EV.x = x0 + (0.0 - x0) * u; EV.d = 500.0 * u * u
            yield 1
        EV.visible = False; EV.trail_n = 0
        # #40 : Chronox tente de le poursuivre ; Ashura apparaît aussitôt devant lui
        D.ts = TS
        C.sujets(CH, AS, meneur=CH); C.camera(True, coupe=True); C.reprise()
        xs = min(CH.x - 60.0, max(170.0, EV.x + 180.0))
        S.act(CH, file(CH, xs, v=30.0))
        yield 5
        yield from C.teleport(AS, x=xs - 62.0, y=C.sol)
        AS.look(CH)
        yield from C.attendre(CH, maxi=40)
        CH.look(AS); CH.pose('idle_combat', 0)
        C.effet('poussiere', CH.x, C.sol, 0.6, sens=1)
        D.ts = 1.0
        yield from C.epuise(AS, CH, dur=6, pose=False)
        C.camera(False)
        yield from L(41, cadre='gros', pose='bras_croises', apres='garde_prete')   # « Tu vas rester avec nous, toi. »
        # #42 : tous les défenseurs se placent autour du hacker
        kit.plan_large(D, CH.x, z=3.7)
        D.mark('m_cercle')
        S.act(LU, court(LU, CH.x + 96, 'court', d=4, pose='en_garde', vers=CH))
        S.act(ER, court(ER, CH.x - 150, 'court', d=34, pose='neutre_garde_profil', vers=CH))
        S.act(IK, court(IK, CH.x + 168, 'court', d=-12, pose='pret_au_combat', vers=CH))
        S.act(HN, court(HN, CH.x + 26, 'court', d=44, pose='genoux_flechis', vers=CH))
        yield 30
        kit.plan_groupe(D, ER, AS, CH, LU, IK)
        yield 44
        fc = D.marks['m_fin_combat']
        kit.musique(D, MUS, debut_s=0.0, db=-1.5, fondu_in=0.3, fondu_out=0.4,
                    cles=[(0, 0.0), (fc, 0.0), (fc + 45, -8.0), (D.N, -8.0)])
        C.fin(); F.fin()
        D.mark('fin')

    D.run(main())
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée (128 s de musique au plus)"""
    D = build(150.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    D = build((fin + 6) / 30.0)
    print('  repères :', {k: v for k, v in D.marks.items() if k.startswith('m_') or k == 'fin'})
    if D.N > 128 * 30: kit.avertir(D, 's26 dépasse 128 s de musique (%.1f s)' % (D.N / 30.0))
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(6, 8))
