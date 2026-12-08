"""s25 — « La rage des deux hérissons » (battements #0–46) — FPE : Le Dernier Fondateur.
Combat 9 : Dark Ashura + Dark Evan contre Chronox (cour -> terrain de sport -> toit -> ciel -> retour au sol), Chronox se
nourrit de leur rage (éclairs noirs, particules aspirées, aura qui grossit) ; puis Evan retient Ashura, redevient normal,
souvenirs, l'énergie sombre d'Ashura se dissipe. Musique de l'utilisateur à partir de 12 s (le « très fort » = 1er impact).

  python3 -I scenes2/s25_rage.py build | png [images…] | (rien = rendu complet -> out/film2/s25.mp4)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2, ui

NOM = 's25'
MUS = 'assets/music/film2/dark_evan_dark_ashura_vs_chronox.mp3'
DEBUT = 12.0             # s24 joue l'intro ; le « très fort » (14 s) tombe sur le 1er impact
LUM = 'orage'            # ciel sombre mais lisible (le ciel noir strié d'erreurs arrive en s26)
F_DEPART = 47            # image où Ashura s'élance (1er impact ≈ image 60 = 14,0 s de musique)
F_EXPLO = 1330           # explosion de Chronox : au plus tard vers cette image (la boucle « encore et encore » s'y cale)
TS = 1.1                 # combat nerveux
SOL_CIEL = -5000.0       # dans le ciel il n'y a pas de sol : on se bat autour de y = 0
VX_DA, VX_DE = 25.0, 15.0

KIT_DA = dict(
    coups_sol=['coup_de_poing', 'combo_poings', 'coup_de_pied', 'griffe', 'combo_poings_2', 'coup_de_pied_haut', 'tranche_chaos',
               'croissant_tranchant', 'double_croissant'],
    coups_air=['coup_de_pied', 'griffe', 'tranche_chaos', 'coup_de_poing', 'croissant_tranchant'],
    lanceur='coup_de_pied_haut', smash='double_croissant', garde=('garde', 4), touche=('touche', 0), projete='projete',
    a_terre='r33_10', se_releve='se_releve_genou', course='court', saut='saute', chute='saute', atterrit=('garde', 4),
    derape='derape', charge=('power_up_court', 3), rayon=('tir_une_main', 2), essouffle=('garde', 4), vol='dash', vole=True,
    vitesse=32.0, scheme='red')
KIT_DE = dict(
    coups_sol=['coup_de_poing', 'combo_poings', 'coup_de_pied', 'combo_poings_2', 'coup_de_pied_tranchant', 'coup_de_pied_haut',
               'balayette_tournoyante', 'rafale_poings', 'coup_de_poing_plonge'],
    coups_air=['coup_de_pied_aerien_pique', 'coup_de_poing', 'coup_de_pied', 'combo_poings'],
    lanceur='uppercut', smash='coup_en_pique', garde=('garde', 0), touche=('touche', 0), projete=('projete', 3),
    a_terre=('a_terre', 0), se_releve='se_releve', course='sprint', saut='saute', chute='tombe', atterrit='atterrit',
    boule='boule', derape=('derape', 2), charge='charge_poings_serres', essouffle=('epuise', 0), vol='vol_dash', vole=True,
    vitesse=46.0, scheme='purple')
KIT_CH = dict(
    coups_sol=['coup_de_poing', 'coup_de_poing_2', 'coup_court', 'double_paume', 'griffe', 'paume_choc', 'griffe_sombre',
               'coup_de_pied', 'coup_de_pied_haut'],
    coups_air=['coup_de_poing', 'griffe', 'coup_de_pied'], lanceur='coup_de_pied_haut', smash='coup_de_pied',
    garde=('garde', 2), touche=('touche', 0), projete=('touche_lourd', 1), a_terre=('atterrit_lourd_se_releve', 0),
    se_releve='atterrit_lourd_se_releve', course='dash', saut='saute', chute='tombe', atterrit='atterrit',
    derape=('dash_arret', 0), charge='charge_tension', rayon=('tir_paume', 3), essouffle=('accroupi_respire', 0),
    scheme='purple')


def portee(vx, vy=5.0, g=0.42, frott=0.99):
    """distance parcourue par une projection « envol » (vol, rebond, glissade) : sert à placer les témoins à l'avance"""
    x = y = 0.0
    while True:
        x += vx; y += vy; vy -= g; vx *= frott
        if y <= 0 and vy < 0: break
    if vx > 6.0:
        vy = 3.0 + 0.1 * vx; vx *= 0.72; y = 0.0
        while True:
            x += vx; y += vy; vy -= 0.6
            if y <= 0 and vy < 0: break
    while vx > 0.7:
        x += vx; vx *= 0.84
    return x


def build(duree=200.0):
    D, S = kit.scene(duree, vue='r2:cour:ruine', lumiere=LUM)
    F = film2.Film(D, 25)
    # souvenirs (#39) : ajoutés d'abord, sous un autre nom, pour que les acteurs principaux gardent le leur
    AM = S.add('ashura', x=-9000, face=1, name='ashura_souvenir', visible=False); AM.pose('neutre')
    AL = S.add('alfa', x=-9000, face=-1, name='alfa_souvenir', visible=False); AL.pose('explique_main_tendue')
    LM = S.add('luna', x=-9000, face=-1, name='luna_souvenir', visible=False); LM.pose('explique_main_tendue')
    # Evan bleu posé SOUS Dark Evan pendant son retour progressif à la normale (#20, fondu enchaîné de ~1,6 s)
    EVN = S.add('evan2', x=-9000, face=1, name='evan_fondu', visible=False); EVN.pose('neutre_profil')
    CH = F.acteur('Chronox', 150, face=-1, pose='bras_croises')
    DA = F.acteur('Ashura', -105, face=1, cle='darkashura', pose='poing_serre')
    DE = F.acteur('Evan', -190, face=1, cle='darkevan', pose='poings_serres')
    LU = F.acteur('Luna', -6000, face=1, pose='mains_devant_visage')
    ER = kit.acteur(D, 'erzo', -6000, face=1, d=22, pose='serieux_3_4')
    IK = kit.acteur(D, 'ink', -6000, face=1, d=10, pose='neutre')
    HN = kit.acteur(D, 'hanane', -6000, face=1, d=28, pose='neutre_poings_sur_hanches')
    etat = dict(niv=0.0, veille=True, n=0, tremble=True)
    aur = {}

    def main():
        C = combat2.Combat(D, S, DA, CH, DE, bornes=(-2400.0, 2400.0))
        C.regle(DA, **KIT_DA); C.regle(DE, **KIT_DE); C.regle(CH, **KIT_CH)

        # ------------------------------------------------------------------ outils de la scène
        def aura_on(A, coul, it=0.85, k=1.6):
            h = A.sh.stand_h * k
            aur[A] = [D.fx('r_aura', 99999, 'under', attach=A, h=h, l=h * 0.4, couleur=coul, sombre=True, intensite=it, eclairs=1),
                      D.fx('r_aura', 99999, 'over', attach=A, h=h, l=h * 0.4, couleur=coul, sombre=True, devant=1.0,
                           intensite=it * 0.6, etincelles=0)]

        def aura_set(A, it, k=None):
            for e, q in zip(aur.get(A, []), (1.0, 0.6)):
                if k is None: D.fx_set(e, intensite=it * q)
                else: D.fx_set(e, intensite=it * q, h=A.sh.stand_h * k, l=A.sh.stand_h * k * 0.42)

        def aura_off(A, fondu=24):
            for e in aur.pop(A, []): D.stop_fx(e, fondu)

        def suit(e, A, n, dy):
            for _ in range(int(n)):
                D.fx_set(e, x=A.x, y=A.y + dy); yield 1

        def rage(pw):
            """Chronox se nourrit du coup : éclairs noirs, particules aspirées, son aura grossit un peu"""
            etat['niv'] = min(1.0, etat['niv'] + 0.011 * pw); etat['n'] += 1
            u = etat['niv']; x, y = CH.x, CH.y + CH.mid
            D.fx('r_eclair', 7 + 2 * pw, 'over', attach=CH, off=(0.0, CH.mid), r=16 + 7 * pw, n=2 + pw, couleur='sombre')
            if pw >= 3:
                D.fx('r_eclair', 9, 'over', x=x + 70 * math.sin(etat['n'] * 2.1), y=y + 240, x2=x, y2=y, couleur='violet')
                C.son('eclair', 0.45, at=x)
            e = D.fx('r_boule', 12 + 3 * pw, 'over', x=x, y=y, r=2.0 + 0.5 * pw, couleur='sombre', sombre=True, aspire=6 + 4 * pw,
                     eclairs=0)
            kit.maintenant(D, suit(e, CH, 12 + 3 * pw, CH.mid), 'fx')
            aura_set(CH, 0.3 + 1.0 * u, 1.3 + 0.9 * u)

        def veille():
            n = 0
            while etat['veille']:
                imps = D.kit['tl']['impacts']
                while n < len(imps):
                    im = imps[n]; n += 1
                    if im['cible'] == 'chronox' and im['attaquant'] in ('darkashura', 'darkevan'): rage(int(im['puissance']))
                yield 1

        def file(A, x, y=None, v=44.0, vers=None, pose=None, trainee=5):
            """A file à toute vitesse (course au sol, vol en l'air) jusqu'en (x, y) : traînée, poussière"""
            S.halt(A)
            y = C.sol if y is None else y
            haut = y > C.sol + 14 or A.y > C.sol + 14
            n = max(2, int(math.hypot(x - A.x, y - A.y) / v))
            if abs(x - A.x) > 2: A.face = 1 if x > A.x else -1
            A.rot = 0.0
            if haut: C._joue(A, 'fly', fps=24, air=True)
            else: C._joue(A, 'run', fps=26, loop='loop', air=False)
            A.trail_n = trainee; A.trail_alpha = 0.45; A.trail_step = 1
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

        def aspiration(srcs, dur, pas=3):
            """#7 / #11 : particules sombres (fumée noire, étincelles violettes) arrachées à srcs, qui filent vers Chronox"""
            for i in range(0, int(dur), pas):
                for j, A in enumerate(srcs):
                    dx = 1 if CH.x > A.x else -1
                    ang = (4 if dx > 0 else 176) + 7 * math.sin(i * 0.9 + j)
                    y = A.y + A.mid + 10 * math.sin(i * 1.3 + 2.0 * j)
                    D.fx('r_ombre', 30, 'over', mode='fumee', x=A.x + dx * 4, y=y, n=6, taille=2.4, dir=ang, ouverture=24,
                         vitesse=5.5, montee=0.0, alpha=0.95)
                    D.fx('r_etincelles', 24, 'over', x=A.x, y=y + 4 * math.cos(i * 0.7), n=5, vitesse=6.5, dir=ang, ouverture=28,
                         g=0.0, couleur='violet', taille=1.1)
                yield pas

        def converge(dur, pas=3):
            """les particules arrivent de partout sur Chronox (gros plan) et s'y engouffrent"""
            for i in range(0, int(dur), pas):
                for q in range(3):
                    a = i * 0.37 + q * 2.1
                    r = 34.0 + 6 * math.sin(i + q)
                    x0, y0 = CH.x + r * math.cos(a), CH.y + CH.mid + 0.8 * r * math.sin(a)
                    ang = math.degrees(math.atan2((CH.y + CH.mid) - y0, CH.x - x0))
                    D.fx('r_etincelles', 16, 'over', x=x0, y=y0, n=4, vitesse=2.4, dir=ang, ouverture=10, g=0.0, couleur='violet',
                         taille=1.0)
                    D.fx('r_ombre', 18, 'over', mode='fumee', x=x0, y=y0, n=3, taille=2.0, dir=ang, ouverture=12, vitesse=2.2,
                         montee=0.0, alpha=0.9)
                yield pas

        def dissipe(A, dur, pas=4):
            """l'énergie sombre s'échappe vers le haut et s'éteint"""
            for i in range(0, int(dur), pas):
                D.fx('r_ombre', 34, 'over', mode='fumee', x=A.x + 6 * math.sin(i * 1.7), y=A.y + A.mid + 4, n=4, taille=2.4, dir=90,
                     ouverture=50, vitesse=1.6, montee=0.1, alpha=0.8 * (1.0 - i / float(dur)))
                yield pas

        def gp_evan(taille=0.8):
            """gros plan d'Evan un peu plus large (piquants entiers), décalé sur le côté : son sous-titre se pose à côté de lui"""
            kit.gros_plan(D, DE, taille=taille, tete=0.15, cote=0.76 if DE.face < 0 else 0.24)

        def colle(A, B, recouvre=3.0):
            """A vient AU CONTACT de B (leurs images se recouvrent de quelques pixels)"""
            a0, a1 = kit.bbox(A)[:2]; b0, b1 = kit.bbox(B)[:2]
            A.warp(A.x + ((b0 + recouvre) - a1 if A.x < B.x else (b1 - recouvre) - a0))

        def tremble(A, n):
            for _ in range(int(n)):
                if not etat['tremble']: return
                A.jit = 0.9; yield 2

        def bornes_cartons(i, maxw=None):
            b = F.bat(i); nom = ui.SUB.get(film2.PERSO[film2._cle(b['qui'])][0], (b['qui'],))[0]
            t = 0; out = []
            for k, c in enumerate(film2.cartons(nom, b['x'], maxw)):
                t += film2.duree_carton(c, k == 0) + int(kit.PAUSE_DIALOGUE); out.append(t)
            return out

        def chaos_blast():
            """#3 : Ashura pousse un cri de rage et libère un Chaos Blast sombre ; Chronox est soufflé"""
            S.halt(DA); DA.look(CH); C.rig.meneur = DA
            DA.play('power_up_court', fps=15, loop='once')
            aura_set(DA, 1.5, 2.1)
            C.son('charge', 0.8, at=DA, dur=0.9, fo=0.2)
            for i in range(20):
                C.rig.trem = i / 20.0
                if i % 5 == 0: C.effet('poussiere', DA.x, C.sol, 0.5, sens=0)
                yield 1
            DA.play('crie', fps=7, loop='once')
            x, y = DA.x, DA.y + DA.mid
            D.flash(5, color=(255, 90, 90), alpha=0.6)
            D.fx('r_explosion', 34, 'over', x=x, y=y, r=120, force=1.0, couleur='chaos', sol=C.sol)
            D.fx('r_onde', 22, 'under', x=x, y=y, r=300, force=1.0, couleur='rouge')
            for k in range(5):
                a = k * 1.3
                D.fx('r_eclair', 12, 'over', x=x, y=y, x2=x + 190 * math.cos(a), y2=y + 40 + 110 * abs(math.sin(a)), couleur='sombre')
            C.explosion(x, C.sol + 14, 1.5, 'red')
            kit.impact(D, DA, CH, 5, 'chaos blast')
            d = 1 if CH.x >= DA.x else -1
            S.halt(CH); C._pose_touche(CH, DA)
            S.act(CH, C._r_envol(CH, d, vx=40.0, vy=6.0, fin='sol'))
            C.rig.meneur = CH; C.rig.trem = 0.0
            aura_set(DA, 0.9, 1.6)
            yield 4

        aura_on(DA, 'chaos', 0.9); aura_on(DE, 'violet', 0.9); aura_on(CH, 'sombre', 0.3, 1.3)
        kit.maintenant(D, veille())

        # ================================================================== COMBAT 9
        # ---- #0 : Ashura fonce sans un mot, Evan le rejoint aussitôt (1er impact sur le « très fort » de la musique)
        yield from C.epuise(DA, CH, dur=0, pose=False)
        DA.pose('poing_serre'); DE.pose('poings_serres'); CH.pose('bras_croises')
        yield from C.jusqua(F_DEPART)
        C.reprise(); D.ts = TS
        yield from C.ruee(DA, CH, 'coup_de_poing', pw=4, ralenti='moyen', reaction=dict(kind='recul', dist=90, dur=14, poussiere=True))
        D.mark('m_impact1')
        yield from C.ruee(DE, CH, 'coup_de_pied_haut', pw=3)
        yield from C.combo(DA, CH, coups=['combo_poings', 'coup_de_pied', 'griffe'], pw=1, pw_fin=2, fin='recul')
        yield from C.combo(DE, CH, coups=['rafale_poings', 'combo_poings_2', 'coup_de_pied_tranchant'], pw=1, pw_fin=3, fin='recul')
        yield from C.clash(DA, CH, 'coup_de_poing', 'coup_de_poing', pw=4, ralenti=None)   # Chronox répond : choc frontal
        # ---- #2 : ping-pong à travers la cour (Ashura l'envoie vers Evan, qui le renvoie aussitôt)
        yield from file(DE, CH.x + 430, vers=CH)
        D.mark('m_ping1')
        yield from C.frappe(DA, CH, 'coup_de_pied_haut', pw=4, recup=2, reaction=dict(kind='envol', vx=30.0, vy=5.0, fin='pieds'))
        yield from C.frappe(DE, CH, 'coup_de_pied', pw=4, recup=2, reaction=dict(kind='envol', vx=34.0, vy=5.5, fin='pieds'))
        yield from C.frappe(DA, CH, 'tranche_chaos', pw=4, recup=2, reaction=dict(kind='envol', vx=38.0, vy=6.0, fin='pieds'))
        yield from C.frappe(DE, CH, 'coup_de_poing_plonge', pw=4, recup=2, reaction=dict(kind='haut', hauteur=130.0, flotte=26))
        yield from C.teleport(DA, x=CH.x - 28, y=CH.y + 64)                       # Chaos Control : au-dessus de lui
        yield from C.smash(DA, CH, 'double_croissant', pw=5, ralenti=None)
        yield from C.attendre(CH, maxi=45)
        # ---- #3 : Chronox tente de se défendre
        yield from C.ruee(CH, DA, 'griffe_sombre', pw=2, res='block')
        yield from C.esquive(DA, CH, 'coup_de_pied_haut', sens='dos')
        yield from C.contre(DA, CH, 'griffe', pw=3)
        yield from C.frappe(CH, DE, 'double_paume', pw=2, res='block')
        yield from C.combo(DE, CH, coups=['coup_de_poing', 'balayette_tournoyante', 'combo_poings', 'coup_de_pied_haut'], pw=1,
                           pw_fin=3, fin='recul', blocs=(0, 1))
        yield from C.rafale(DA, CH, dur=34, fin='A')
        if DA.x > CH.x: yield from C.teleport(DA, x=CH.x - 60)
        D.mark('m_terrain')
        yield from C.projection(DA, CH, 'croissant_tranchant', pw=5, vx=34.0, ralenti=None)   # à l'autre bout de la cour…
        yield from C.frappe(DE, CH, 'coup_de_pied_tranchant', pw=4, recup=2, reaction=dict(kind='envol', vx=20.0, vy=6.0, fin='sol'))
        yield from C.attendre(CH, maxi=70)                                         # … jusqu'au terrain de sport
        yield from C.teleport(DA, devant=CH)
        yield from C.frappe(CH, DA, 'coup_de_poing_2', pw=3, res='block')
        yield from C.combo(DA, CH, coups=['coup_de_pied', 'combo_poings', 'coup_de_pied_haut'], pw=1, pw_fin=3, fin='recul')
        yield from C.projection(DA, CH, 'tranche_chaos', pw=4, vx=22.0, ralenti=None, fin='pieds')   # Evan le cueille au vol
        yield from C.lanceur(DE, CH, pw=3)
        yield from C.combo_aerien(DE, CH, coups=['coup_de_pied_aerien_pique', 'coup_de_poing', 'combo_poings'])
        yield from C.smash(DE, CH, pw=4, ralenti=None)
        yield from file(DE, CH.x - 270, vers=CH)
        yield from C.teleport(DA, x=CH.x - 50)
        D.mark('m_blast')
        yield from chaos_blast()
        # ---- Evan traverse l'explosion et l'expédie sur le TOIT
        yield from C.change_lieu(DE, CH, 'cour', lumiere=LUM, etat='toit', coup='coup_de_pied_haut', x=-650.0, vx=44.0,
                                 bornes=(-1300.0, 1300.0))
        D.mark('m_toit')
        DA.warp(DE.x - 90, C.sol); C._pose(DA, 'guard', air=False)
        yield from C.attendre(CH, maxi=70)
        yield from C.teleport(DA, x=CH.x + 200, y=C.sol)                           # Chaos Control : de l'autre côté
        yield from C.boules(DA, CH, n=4, esquives=(1,), scheme='red')              # lances du chaos
        yield from C.ruee(DE, CH, 'balayette_tournoyante', pw=3)
        yield from C.esquive(DE, CH, 'coup_de_pied', sens='arriere')               # Chronox riposte : dans le vide
        yield from C.frappe(CH, DE, 'coup_de_poing', pw=3)                         # … puis place enfin un coup
        yield from C.teleport(DA, derriere=CH)                                     # Ashura est déjà dans son dos
        yield from C.combo(DA, CH, coups=['griffe', 'combo_poings_2', 'coup_de_pied', 'croissant_tranchant'], pw=1, pw_fin=3,
                           fin='recul')
        yield from C.rafale(DE, CH, dur=30, fin='A')
        yield from C.combo(DE, CH, coups=['combo_poings_2', 'coup_de_pied', 'rafale_poings', 'enchainement_long_uppercut'], pw=1,
                           pw_fin=3, fin='haut')
        # ---- Ashura l'envoie dans le CIEL
        yield from C.change_lieu(DA, CH, 'ciel', lumiere=LUM, coup='coup_de_pied_haut', sol=SOL_CIEL, haut=-SOL_CIEL, x=0.0, vx=42.0)
        D.mark('m_ciel')
        d = 1 if CH.x >= DA.x else -1
        DE.warp(CH.x + d * 560, CH.y - 10); C._pose(DE, 'fly', air=True); DE.look(CH)
        DA.warp(CH.x - d * 700, CH.y); C._pose(DA, 'fly', air=True)
        yield from C.frappe(DE, CH, 'coup_de_pied_aerien_pique', pw=4, recup=2, reaction=dict(kind='envol', vx=28.0, vy=7.0, g=0.3))
        yield from C.attendre(CH, maxi=7)
        yield from C.teleport(DA, x=CH.x - d * 230, y=CH.y + 16)                   # Chaos Control sur sa route
        yield from C.frappe(DA, CH, 'tranche_chaos', pw=4, recup=2, reaction=dict(kind='envol', vx=30.0, vy=8.0, g=0.3))
        yield from C.attendre(CH, maxi=7)
        yield from file(DE, CH.x + d * 380, CH.y + 50, v=70.0, vers=CH)
        yield from C.combo_aerien(DE, CH, coups=['coup_de_poing', 'coup_de_pied', 'combo_poings'])
        yield from C.frappe(DE, CH, 'coup_de_pied_aerien_pique', pw=4, recup=2, reaction=dict(kind='envol', vx=8.0, vy=17.0, g=0.45))
        yield from C.attendre(CH, maxi=8)                                          # droit vers le haut…
        yield from C.teleport(DA, x=CH.x + 30, y=CH.y + 70)
        yield from C.frappe(DA, CH, 'coup_de_pied', pw=4, recup=2, reaction=dict(kind='envol', vx=26.0, vy=-6.0, g=0.3))
        yield from C.attendre(CH, maxi=7)                                          # … Ashura le rabat en diagonale…
        yield from file(DE, CH.x - 300, CH.y - 70, v=70.0, vers=CH)
        yield from C.frappe(DE, CH, 'coup_de_poing', pw=4, recup=2, reaction=dict(kind='envol', vx=10.0, vy=15.0, g=0.45))
        yield from C.attendre(CH, maxi=8)                                          # … Evan le renvoie vers le haut
        yield from C.teleport(DA, x=CH.x - 34, y=CH.y + 62)
        D.mark('m_smash')
        yield from C.frappe(DA, CH, 'double_croissant', pw=5, ralenti='fort!', recup=3,
                            reaction=dict(kind='bas', angle=64.0, vitesse=30.0, releve=False))
        yield 8
        # ---- #4 : RETOUR AU SOL — Chronox tombe du ciel et s'écrase dans la cour
        decor2.pose(D, 'cour', lumiere=LUM, etat='ruine'); C.sol = 0.0; C.bornes = (-2400.0, 2400.0)
        CH.warp(-195.0, 520.0); CH.rot = 0.0
        S.act(CH, C._r_bas(CH, 1, vitesse=32.0, angle=66.0, releve=False))
        DA.warp(CH.x - 640, 0.0); C._pose(DA, 'guard', air=False)
        DE.warp(CH.x - 760, 0.0); C._pose(DE, 'guard', air=False)
        C.rig.meneur = CH; C.rig.resync(True)
        D.mark('m_sol')
        yield 2
        yield from C.attendre(CH, maxi=60)
        yield from C.teleport(DA, x=CH.x - 58, y=0.0)
        S.act(DE, file(DE, CH.x - 250, vers=CH))
        # « JE VAIS TE FAIRE PAYER ! » : la caméra de combat se resserre sur Ashura (et Chronox qu'il frappe) le temps du cri
        def plan_cri(n):
            C.sujets(DA, CH, meneur=DA); C.rig.serre = 1.45
            yield n
            C.sujets(DA, CH, DE, meneur=DA); C.rig.serre = 1.0
        n5 = F.bg(5, pos='cri')
        fin5 = D.f + n5
        kit.maintenant(D, plan_cri(n5))
        # ---- #6-8 : il frappe encore et encore ; à chaque impact l'aura de Chronox grandit ; Evan le remarque
        ins = {}
        def insert_evan():
            C.camera(False)
            DE.pose('neutre'); DE.look(CH)
            gp_evan(0.9)
            kit.maintenant(D, aspiration((DE,), 30))
            yield 34
            C.camera(True, coupe=True)
        coups = ['coup_de_poing', 'coup_de_pied', 'combo_poings', 'griffe', 'coup_de_pied_haut', 'combo_poings_2', 'tranche_chaos']
        k = 0
        while (k < 15 or 'fin' not in ins or D.f < ins['fin'] + 12) and D.f < F_EXPLO - 20:
            yield from C.frappe(DA, CH, coups[k % len(coups)], pw=3 if k % 3 == 2 else 2, vite=1.2, recup=2,
                                reaction=dict(kind='recul', dist=5, dur=4, garde=False))
            k += 1
            if 'fin' not in ins and k >= 10 and D.f >= fin5 + 10:           # l'insert vient APRÈS la fin du cri
                ins['fin'] = D.f + 34; kit.maintenant(D, insert_evan())
        # ---- #9 : Chronox encaisse un dernier coup puis repousse les deux d'une explosion bien plus puissante
        yield from C.frappe(DA, CH, 'coup_de_poing', pw=3, recup=2, reaction='aucune')
        S.halt(CH); CH.look(DA); CH.play('charge_2', fps=15, loop='once')
        C.rig.meneur = CH
        yield 8
        x, y = CH.x, CH.y + CH.mid
        etat['veille'] = False
        C.ralenti('fort!', at=0)
        D.flash(6, color=(200, 140, 255), alpha=0.8)
        D.fx('r_explosion', 40, 'over', x=x, y=y, r=160, force=1.0, couleur='violet', sol=C.sol)
        D.fx('r_onde', 26, 'under', x=x, y=y, r=440, force=1.0, couleur='violet')
        D.fx('r_onde', 22, 'under', x=x, y=C.sol, r=380, plat=0.26, force=1.0)
        for q in range(6):
            a = q * 1.05
            D.fx('r_eclair', 14, 'over', x=x, y=y, x2=x + 260 * math.cos(a), y2=y + 30 + 150 * abs(math.sin(a)), couleur='sombre')
        C.explosion(x, C.sol + 12, 1.6, 'purple')
        C.son('souffle', 0.9, at=x)
        kit.impact(D, CH, DA, 5, 'explosion de Chronox')
        xg = min(DA.x - portee(VX_DA), DE.x - portee(VX_DE))                        # les témoins, là où ils vont retomber
        for a, dx in ((LU, 150), (ER, 215), (IK, 280), (HN, 340)): a.warp(xg - dx, 0.0)
        for A, vx in ((DA, VX_DA), (DE, VX_DE)):
            S.halt(A); C._pose_touche(A, CH)
            S.act(A, C._r_envol(A, -1, vx=vx, vy=5.0, fin='sol', releve=False))
        D.mark('m_explo')
        C.sujets(DA, DE, meneur=DA)
        aura_set(CH, 1.35, 2.3)
        yield 20
        CH.pose('bras_croises'); CH.look(DA)
        yield from C.attendre(DA, DE, maxi=150)

        # ================================================================== DIALOGUE (#10–46)
        D.ts = 1.0
        yield from C.epuise(DA, DE, dur=14, pose=False)
        C.camera(False)
        D.mark('m_dialogue')
        # Chronox s'est avancé vers eux pendant qu'ils se relevaient (hors champ) : la ruée de #13-14 reste courte et lisible
        CH.warp(DE.x + 360.0, 0.0); CH.look(DA)
        kit.plan_a_deux(D, DA, DE)
        DE.look(CH); DE.play('se_releve', fps=9, loop='once')
        # #7 / #11 : la rage des deux s'échappe en particules sombres qui filent vers Chronox (plan large, puis gros plan d'Evan)
        kit.maintenant(D, aspiration((DA, DE), 26 + F.duree(10) + 40))
        yield 26
        DE.pose('neutre')
        gp_evan()
        yield from F.L(10, pose='neutre')                                           # « Attends... »
        # #11 : les particules noires sont attirées vers Chronox
        kit.plan_a_deux(D, DA, DE)
        yield 40
        kit.gros_plan(D, CH, taille=0.95)
        D.fx('r_boule', 46, 'over', x=CH.x - 9, y=CH.y + CH.mid + 2, r=3.2, couleur='sombre', sombre=True, aspire=24, eclairs=0)
        kit.maintenant(D, converge(42))
        aura_set(CH, 1.5, 2.5)
        yield 44
        DE.look(DA)
        gp_evan()
        yield from F.L(12, pose='main_tendue_stop')                                 # « Ashura, arrête ! »
        # #13-14 : Ashura ne l'écoute pas, il fonce de nouveau VERS CHRONOX ; Evan le rattrape et l'intercepte devant lui
        # plan large bref : Ashura se relève face à Chronox, qu'on voit au fond à droite ; le cadre se resserre pendant la ruée
        C.rig.zmin = 2.6
        C.sujets(DA, DE, CH, meneur=DA); C.camera(True, coupe=True); C.reprise()
        DA.look(CH); DA.play('se_releve_genou', fps=12, loop='once')
        yield 20
        xm = CH.x - 200.0
        S.act(DE, file(DE, xm + 26, v=40.0, vers=DA, pose='main_tendue_stop', trainee=2))   # traînées courtes : ruée nette
        yield from file(DA, xm - 20, v=24.0, vers=CH, pose='poing_en_avant', trainee=2)
        yield from C.attendre(DE)
        DE.look(DA); DA.look(CH); colle(DE, DA)
        C.rig.zmin = 3.4
        C.camera(False)
        kit.plan_a_deux(D, DA, DE, z=9.0, yeux=0.38)                                 # coupe au contact : plan moyen sur la
        C.effet('poussiere', DA.x, C.sol, 0.6, sens=0); C.son('garde', 0.8, at=DA)   # saisie d'Evan
        D.cam.shake(4.0, 6)
        D.mark('m_intercepte')
        yield 16
        yield from C.epuise(DA, DE, dur=0, pose=False)
        C.camera(False)
        kit.plan_a_deux(D, DA, DE)
        kit.maintenant(D, tremble(DA, 300))
        yield from F.L(15, pos='cri', pose='cri', apres='poing_en_avant')           # « LÂCHE-MOI ! »
        kit.champ(D, DE, DA)
        yield from F.L(16, pose='crie_profil', apres='main_tendue_stop')            # « Ça sert à rien ! Tu le rends plus fort ! »
        kit.champ(D, DA, DE)
        yield from F.L(17, pos='cri', pose='cri', apres='poing_en_avant')           # « JE M'EN FOUS ! »
        # #18 : Ashura repousse Evan
        etat['tremble'] = False
        kit.plan_a_deux(D, DA, DE, remplir=0.5)
        yield from C.frappe(DA, DE, 'coup_de_poing', pw=2, res='block', pousse=64.0, recup=3)
        yield from C.attendre(DE)
        D.mark('m_repousse')
        yield from F.L(19, cadre='gros', pos='cri', pose='cri', apres='poing_serre')   # « IL L'A SUPPRIMÉE ! »
        # #20 : Evan redevient progressivement normal (~2 s) : l'aura s'éteint, l'énergie sombre s'échappe, le noir fond en bleu
        DE.look(DA)
        gp_evan(0.9)
        DE.pose('neutre')
        aura_off(DE, 62)
        kit.maintenant(D, dissipe(DE, 56))
        D.mark('m_evan_normal')
        yield 12
        EVN.warp(DE.x, DE.y); EVN.face = DE.face; EVN.d = DE.d; EVN.pose('neutre_profil'); EVN.alpha = 0.0; EVN.visible = True
        for i in range(1, 49):                     # Evan bleu apparaît SOUS Dark Evan, puis Dark Evan s'efface (pas de flash)
            EVN.alpha = min(1.0, i / 24.0); DE.alpha = 1.0 - min(1.0, max(0.0, (i - 12) / 36.0))
            yield 1
        C.devient(DE, 'evan2', garde=('garde_bloque', 2)); DE.pose('neutre_profil'); DE.look(DA); DE.alpha = 1.0
        EVN.visible = False
        yield 10
        gp_evan()
        yield from F.L(21, pose='pret_poings', apres='neutre_profil')                # « Je sais ! »
        yield from F.L(22, cadre='gros', pos='cri', pose='cri', apres='neutre')      # « NON, TU SAIS PAS ! »
        D.mark('m_silence')
        kit.plan_a_deux(D, DA, DE)                                                   # #23 : silence
        yield 44
        D.mark('m_soeur')
        yield from F.L(24, cadre='gros', pose='neutre')                              # « C'était ma sœur... »
        gp_evan()                                                                    # #25 : Evan baisse la tête
        yield 8
        DE.pose('tete_baissee')
        yield 22
        yield from F.L(26, pose='tete_baissee')                                      # « C'était aussi mon amie. »
        aura_set(DA, 0.6)
        kit.gros_plan(D, DA)                                                         # #27 : Ashura s'immobilise
        yield 30
        # #28 (longue réplique, 5 cartons au même corps que les autres : plan à deux, puis Evan tête basse, cadré assez
        # large pour que le texte passe sous lui et non sur son corps)
        MW28 = 1240
        def plans28():
            b = bornes_cartons(28, MW28)
            if len(b) >= 3:
                yield b[1] - 1
                gp_evan(0.72); DE.pose('tete_baissee')
        kit.plan_a_deux(D, DA, DE)
        kit.maintenant(D, plans28())
        yield from F.L(28, pose='abattu', maxw=MW28)
        DE.pose('neutre_profil'); DE.look(CH)                                        # #29 : Evan regarde Chronox
        kit.gros_plan(D, CH, taille=1.0)
        yield 34
        gp_evan()                                                                    # colère retenue, tourné vers Chronox
        yield from F.L(30, pose='pret_poings', apres='neutre_profil', maxw=800)      # « … lui arracher la tête ? »
        DA.look(DE); kit.gros_plan(D, DA)                                            # #31 : Ashura le regarde sans répondre
        yield 30
        DE.look(DA); kit.plan_a_deux(D, DA, DE)
        yield from F.L(32, geste='parle_explique', apres='neutre_profil')            # « Mais regarde ce qu'on est en train de faire… »
        # les témoins se sont rapprochés pendant la dispute (hors champ depuis l'interception)
        LU.warp(min(DA.x, DE.x) - 150.0, 0.0)
        for a, dx in ((ER, 65), (IK, 130), (HN, 190)): a.warp(LU.x - dx, 0.0)
        kit.gros_plan(D, LU)                                                         # #33 : Luna, inquiète
        yield 36
        kit.champ(D, DE, DA)
        yield from F.L(34, pose='neutre_profil')                                     # « On peut plus protéger ceux qu'on a déjà perdus. »
        kit.plan_groupe(D, LU, DA, DE)                                               # #35 : Luna fait un pas vers son frère
        LU.play('marche', fps=10, loop='loop')
        yield from D.move(LU, dx=40, dur=24, e='lin')
        LU.pose('mains_devant_visage')
        yield 8
        gp_evan()
        # (pas 'tend_la_main' : son image r70_6 regarde à GAUCHE sur la planche alors que le catalogue dit D -> main tendue dans le dos)
        yield from F.L(36, geste='parle_tend_la_main_paume', apres='neutre_profil', maxw=800)   # « … protéger ceux qui sont là. »
        # #37 : Ashura regarde Luna, son aura sombre vacille
        def vacille(n):
            for i in range(int(n)):
                aura_set(DA, 0.7 if (i // 3) % 2 == 0 else 0.12); yield 1
            aura_set(DA, 0.3)
        DA.look(LU); kit.gros_plan(D, DA)
        kit.maintenant(D, vacille(44))
        D.mark('m_vacille')
        yield 46
        yield from F.L(38, cadre='gros', pose='mains_devant_visage')                 # « Ashura... »
        # #39 : les souvenirs d'Alfa laissent place à ceux passés avec Luna (3 s)
        D.flash(7, alpha=0.9)
        vis = [a for a in D.actors if a.visible]
        for a in vis: a.visible = False
        aura_set(DA, 0.0); aura_set(CH, 0.0)
        decor2.pose(D, 'memoire', lumiere='noir')
        AM.warp(-22.0, 0.0); AL.warp(24.0, 0.0); LM.warp(24.0, 0.0)
        AM.visible = AL.visible = True; AM.look(AL)
        kit.sfx(D, 'ambiance/coeur/battement_coeur_lent_01', 0.7, dur=3.2, fi=0.3, fo=0.6)
        kit.plan_a_deux(D, AM, AL)
        D.mark('m_souvenir')
        yield 40
        LM.visible = True; LM.alpha = 0.0
        for i in range(1, 15):
            AL.alpha = 1.0 - i / 14.0; LM.alpha = i / 14.0
            yield 1
        AL.visible = False
        yield 36
        D.flash(7, alpha=0.9)
        AM.visible = LM.visible = False
        decor2.pose(D, 'cour', lumiere=LUM, etat='ruine')
        for a in vis: a.visible = True
        aura_set(DA, 0.3); aura_set(CH, 1.5)
        LU.warp(DA.x - 84, 0.0)
        # #40 : Ashura ferme les yeux, respire ; son énergie sombre se dissipe
        kit.gros_plan(D, DA, taille=1.0)
        yield 10
        aura_off(DA, 40)
        DA.play('retour_forme_normale', fps=5, loop='once')
        yield 46
        D.flash(5, alpha=0.6)
        C.devient(DA, 'ashura'); DA.pose('yeux_fermes_tete_basse'); DA.look(LU)
        D.mark('m_ashura_normal')
        yield 30
        yield from F.L(41, cadre='gros', pose='regard_baisse')                       # « ...Putain. »
        # #42 : Luna s'approche et pose sa main sur son bras
        kit.plan_a_deux(D, LU, DA)
        x0 = LU.x; LU.pose('explique_main_tendue'); colle(LU, DA, 4.0); xf = LU.x; LU.warp(x0)
        LU.play('marche', fps=10, loop='loop')
        yield from D.move(LU, x=xf, dur=max(8, int(abs(xf - x0) / 1.8)), e='lin')
        LU.pose('explique_main_tendue')
        D.mark('m_main')
        yield 14
        yield from F.L(43, pose='explique_main_tendue')                              # « On est toujours là. »
        DA.pose('yeux_fermes_tete_basse')                                            # #44 : il hoche légèrement la tête
        yield 12
        DA.pose('neutre')
        yield 22
        # #45-46 : Chronox, déçu
        CH.look(DA); CH.pose('bras_croises')
        kit.gros_plan(D, CH)
        yield 30
        yield from F.L(46, pose='haussement_epaules', apres='bras_croises')          # « Quelle perte de temps. »
        yield 16
        # fond sonore continu (vrais enregistrements de vent, 25 s chacun, enchaînés en fondu croisé : aucun ne s'arrête sec) ;
        # silence net seulement pendant « Silence. » (#23, entre la fin de « NON, TU SAIS PAS ! » et « C'était ma sœur... »)
        def fond(f0, f1, fichiers, db, fi=1.0, fo=1.0, seg=23.0, x=1.5):
            t, fin, k = f0 / float(kit.FPS), f1 / float(kit.FPS), 0
            while t < fin - 0.05:
                nom, moy = fichiers[k % len(fichiers)]
                d = min(seg, fin - t); der = t + d >= fin - 0.05
                kit.sfx(D, nom, 10 ** ((db - moy) / 20.0), f=int(round(t * kit.FPS)), align=False, dur=d + (0.0 if der else x),
                        fi=fi if k == 0 else x, fo=fo if der else x)
                t += d; k += 1
        V_FORT = ('ambiance/vent/vent_fort_arbres_01', -26.4)
        V_FORET = ('ambiance/vent/vent_foret_01', -23.8)
        V_PARC = ('ambiance/vent/vent_parc_01', -26.0)       # mesuré ~6 dB plus bas que les deux autres une fois mixé
        fond(0, D.marks['m_silence'] + 4, [V_FORT, V_FORET, V_FORT], -37.5, fi=0.4, fo=0.4)
        fond(D.marks['m_soeur'] - 6, D.N, [V_FORET, V_PARC, V_FORT, V_FORET], -36.0, fi=0.5, fo=1.0)
        fe = D.marks['m_explo']; fi = D.marks['m_intercepte']; fn = D.marks['m_evan_normal']
        kit.musique(D, MUS, debut_s=DEBUT, db=-1.0, fondu_in=0.05, fondu_out=0.5,
                    cles=[(0, 0.0), (fe + 20, 0.0), (fe + 80, -7.0), (fi, -8.0), (fn, -15.0), (fn + 170, -60.0), (D.N, -60.0)])
        C.fin(); F.fin()
        D.mark('fin')

    D.run(main())
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    D = build((fin + 6) / 30.0)
    print('  repères :', {k: v for k, v in D.marks.items() if k.startswith('m_') or k == 'fin'})
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(0, 8))
