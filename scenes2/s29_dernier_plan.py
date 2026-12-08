"""s29 « Le dernier plan » (film 2, acte VI) — battements #0 à #52. Scène de DIALOGUE (dramatique, intime).

Le toit en ruine de l'école (décor `cour` état `toit`, crépuscule assombri) au-dessus du champ de bataille : au loin, en l'air,
Burning Luna et Super Ink tiennent Chronox (cristal). Evan (forme normale : il ne vole pas) bondit jusqu'au toit où Super Ashura
s'est posé.
  #0–1   plan large du combat au loin ; Evan bondit sur le toit à côté d'Ashura.
  #2–43  dialogue en plans rapprochés (portraits d'Evan, gros plans d'Ashura) ; #20 explosion au loin, Ink projeté ;
         #35 flash d'Alfa (décor `memoire`, 2 s) ; #38 la main sur l'épaule ; #40 Ashura regarde Luna au loin.
  #44–52 Evan s'élève (aura dorée), #45–48 ; transformation SUPER EVAN (#49, caption #50) ; il part vers le ciel (décor `ciel`,
         traînée dorée, #51) ; Ashura reste immobile puis retourne au combat (#52).
Musique : sad_orchestral_theme.flac très bas jusqu'à ce qu'Evan s'élève, puis evan_sacrifice.mp3 de 0 à 17 s qui finit
exactement avec la scène (s30 la reprend à 17 s).

  python3 -I scenes2/s29_dernier_plan.py build | png [images…] | (rien) -> out/film2/s29.mp4
"""
import os, sys, math, glob, subprocess
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
from engine import kit, film2, decor2, paths
from engine.gfx import W, H
import s28_fondateurs_unis  # noqa: F401  (enregistre la peau « burning » de Luna)
import s33_s36_commun as K

NOM = 's29'
SAD = 'assets/music/libres/06_tristesse_perte/sad_orchestral_theme.flac'
SAC = 'assets/music/film2/evan_sacrifice.mp3'
FIN_MUS = 17.0                 # la musique d'Evan finit à 17 s pile avec la scène (s30 reprend à 17 s)
LUM = 'crepuscule'
XA, XE = 46.0, -34.0           # places d'Ashura et d'Evan sur le toit
XF = 330.0                     # le combat au loin (en l'air, au-dessus de la cour)
MEM = -6000.0


def musique_s29(F0, n):
    """un seul fichier de musique par scène : sad_orchestral (bas) puis evan_sacrifice.mp3 lancée à l'image F0"""
    d = os.path.join(paths.ROOT, 'work', NOM); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 's29_musique_f%d_n%d.wav' % (F0, n))
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(d, 's29_musique_f*.wav')) + glob.glob(os.path.join(kit.WORK, 'musique', 's29_musique_f*_48k.wav')):
            os.remove(old)
        t0 = F0 / 30.0
        fc = ('[0:a]aresample=48000,volume=-13dB,afade=t=in:st=0:d=3,afade=t=out:st=%.2f:d=2.5,atrim=0:%.2f[a];'
              '[1:a]aresample=48000,adelay=%d:all=1[b];[a][b]amix=inputs=2:normalize=0:duration=longest,apad[m]'
              % (max(0.0, t0 - 1.0), t0 + 2.0, round(t0 * 1000)))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(paths.ROOT, SAD), '-i', os.path.join(paths.ROOT, SAC),
                        '-filter_complex', fc, '-map', '[m]', '-t', '%.2f' % (n / 30.0 + 1.0), '-ar', '48000', '-ac', '2', p], check=True)
    return p


def build(duree=200.0, F0=None):
    D, S = kit.scene(duree, vue='r2:cour:toit', lumiere=LUM)

    def toit():
        decor2.pose(D, 'cour', lumiere=LUM, etat='toit', garde=False)
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('cour', 'orage', 'toit'), 0.35)
    toit()
    F = film2.Film(D, 29)
    AS = F.acteur('Ashura', x=XA, face=-1, cle='superashura', pose='neutre')
    EV = F.acteur('Evan', x=-460, face=1, pose='neutre_profil')
    EVS = F.acteur('Evan', x=XE, face=1, cle='superevan', pose='vol_immobile')
    X = F.acteur('Chronox', x=XF + 70, face=-1, cle='chronox2')
    LU = F.acteur('Luna', x=XF - 60, face=1)
    IK = F.acteur('Ink', x=XF - 20, face=1, cle='superink')
    F.lie('Evan', EV)
    AM = kit.acteur(D, 'ashura', MEM - 24, 1); AL = kit.acteur(D, 'alfa', MEM + 24, -1)
    AM.pose('neutre'); AL.pose('explique_main_tendue')
    AM.visible = AL.visible = False
    EVS.visible = False
    LU.skin = 'burning'
    LOIN = (X, LU, IK)
    for a, y, d in ((X, 120.0, 110.0), (LU, 100.0, 110.0), (IK, 140.0, 110.0)):
        a.y = y; a.d = d; a.air = True; a.shadow = False
    X.play(K.nom(X, 'flotte', 'idle'), fps=8, loop='loop')
    LU.pose(K.nom(LU, 'chute_bras_ecartes', 'neutre_bras_croises'), air=True)
    IK.pose(K.nom(IK, 'levitation_aura', 'neutre'), air=True)
    TOUS = [AS, EV, EVS]
    st = dict(caches=[])

    # ---------------------------------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible: a.visible = False; st['caches'].append(a)

    def gp(a, taille=0.82, tete=0.11, **kw):
        """gros plan cadré sur l'image AFFICHÉE (grands portraits d'Evan compris) ; l'autre sort du cadre"""
        tous(); seul(a)
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def gpE(pose, taille=0.95, **kw):
        EV.face = 1; EV.pose(pose)
        return gp(EV, taille=taille, **kw)

    def gpA(pose, taille=0.8, **kw):
        AS.face = -1; AS.pose(K.nom(AS, pose, 'neutre'))
        return gp(AS, taille=taille, **kw)

    def deux(**kw):
        tous(); EV.pose('neutre_profil') if EV.anim is None or EV.anim.startswith('portrait') else None
        return kit.plan_a_deux(D, EV, AS, **kw)

    def ambiance():
        while True:
            son('ambiance/vent/vent_fort_village_01', 0.30, dur=25.0, fi=2.0, fo=2.0)
            son('puissance/grondements/grondement_fond_01', 0.10, dur=20.0, fi=3.0, fo=3.0)
            yield 22 * 30

    def combat_loin():
        """le combat continue au loin : Luna et Ink harcèlent Chronox (va-et-vient, éclats, petites explosions)"""
        k = 0
        while True:
            k += 1
            for a, dx in ((LU, -60.0), (IK, -20.0)):
                if a.visible and not a.__dict__.get('_projete'):
                    a.x = XF + dx + 26.0 * math.sin(D.f * 0.045 + (1.7 if a is IK else 0.0))
            if k % 95 == 30 and X.visible:
                xx = XF + 30 + 40 * math.sin(k)
                D.fx('r_explosion', 30, 'over', x=xx, y=120.0, r=40, force=0.5, couleur='or' if k % 2 else 'rouge', debris=0, d=110.0)
                son('puissance/explosions/explosion_moyenne_0%d' % (1 + k % 9), 0.10, at=xx)
            yield 1

    def bond():
        """#0 : Evan bondit (forme normale : grand saut, pas de vol) jusqu'au toit, à côté d'Ashura"""
        x0, x1, n = EV.x, XE, 34
        son('combat/whoosh/whoosh_tissu_02', 0.4)
        EV.play('saute', fps=14, loop='once')
        for i in range(1, n + 1):
            u = i / n
            EV.x = x0 + (x1 - x0) * u
            EV.y = 190.0 * math.sin(math.pi * u) + (0.0 if u > 0.5 else 0.0)
            if i == n // 2: EV.play('tombe_bras_ecartes', fps=8, loop='loop', air=False)
            yield 1
        EV.y = 0.0
        EV.play('atterrit', fps=10, loop='once')
        son('combat/pas/pas_herbe_01', 0.3)
        yield 8
        EV.pose('neutre_profil')

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        tache(ambiance()); tache(combat_loin())
        # #0–1 : le combat au loin, Evan arrive
        kit.plan_large(D, 260.0, z=2.0, pieds=0.84, hc=40.0, duree=150, pousse=1.05, label='#0 le combat au loin')
        yield 70
        D.cam.to(80, 'io', cx=0.0)
        yield from bond()
        yield 10
        kit.plan_a_deux(D, EV, AS, duree=120, label='#1 Evan rejoint Ashura')
        AS.look(EV); EV.look(AS)
        yield 40
        AS.pose('dos_trois_quarts'); AS.face = 1
        yield 20
        AS.face = -1; AS.pose('neutre')
        yield 30
        gpE('portrait_serieux', label='#2')
        yield 4
        yield from F.L(2)
        gpA('poing_serre', label='#3')
        yield 4
        yield from F.L(3)
        gpE('portrait_explique', label='#4')
        yield 4
        yield from F.L(4)
        # #5 : il regarde le ciel
        tous(); EV.face = 1; EV.play('regarde_en_l_air', fps=6, loop='once')
        kit.gros_plan(D, EV, taille=1.0, duree=80, label='#5 il regarde le ciel')
        yield 40
        EV.pose('regarde_en_l_air')
        yield 30
        yield from F.L(6, cadre=None)
        gpA('neutre', label='#7')
        yield 4
        yield from F.L(7)
        gpE('portrait_explique', label='#8')
        yield 4
        yield from F.L(8)
        gpA('neutre', label='#9')
        yield 4
        yield from F.L(9)
        # #10 : silence
        gpE('portrait_yeux_fermes', taille=0.9, duree=90, pousse=1.05, label='#10 il ne répond pas')
        yield 66
        yield from F.L(11)
        gpA('reflexion', label='#12')
        yield 4
        yield from F.L(12)
        gpE('portrait_serieux', label='#13')
        yield 4
        yield from F.L(13)
        # #14 : Ashura comprend
        gpA('neutre', taille=0.9, duree=70, pousse=1.06, label='#14 Ashura comprend')
        yield 40
        AS.jit = 0.6
        yield 20
        AS.jit = 0.0
        yield from F.L(15)
        gpE('portrait_serieux', label='#16')
        yield 4
        yield from F.L(16)
        gpA('cri', taille=0.75, label='#17')
        D.cam.shake(2.0, 10)
        yield 2
        yield from F.L(17, pos='cri')
        gpE('portrait_face_colere', label='#18')
        yield 2
        yield from F.L(18, pos='cri')
        gpA('pointe_du_doigt', label='#19')
        yield 2
        yield from F.L(19, pos='cri')
        # #20 : énorme explosion derrière eux, Ink projeté
        tous(); EV.pose('neutre_profil'); AS.pose('neutre')
        kit.plan_large(D, 300.0, z=2.3, pieds=0.84, hc=40.0, duree=110, pousse=1.04, label='#20 explosion, Ink projeté')
        yield 10
        D.fx('r_explosion', 50, 'over', x=XF - 10, y=135.0, r=120, force=1.2, couleur='rouge', debris=0, d=110.0)
        D.flash(5, alpha=0.5)
        son('puissance/explosions/explosion_enorme_02', 0.7, at=XF)
        D.cam.shake(5.0, 16)
        IK.__dict__['_projete'] = True
        IK.play('projete_en_arriere', fps=10, loop='once', air=True)
        yield from D.move(IK, x=XF - 380, y=60.0, dur=30, e='out')
        IK.pose('levitation_calme', air=True)
        AS.face = 1; EV.face = 1
        yield 30
        tache(D.move(IK, x=XF - 40, y=140.0, dur=90))
        tous(); EV.face = 1; EV.pose('pointe_du_doigt')
        kit.gros_plan(D, EV, taille=1.0, duree=100, label='#21')
        yield 2
        yield from F.L(21, pos='cri', apres='neutre_profil')
        IK.__dict__['_projete'] = False
        # #22 : Ashura serre les poings
        gpA('poing_serre', taille=0.9, duree=60, pousse=1.06, label='#22 il serre les poings')
        AS.jit = 0.5
        yield 46
        AS.jit = 0.0
        gpE('portrait_main_poitrine', taille=0.9, duree=F.duree(23) // 2 + 10, label='#23')
        yield 4
        n23 = F.bg(23)
        yield n23 // 2
        gpA('neutre', taille=0.8, duree=n23 // 2 + 10, label='#23 Ashura écoute')
        yield n23 - n23 // 2
        gpA('cri', taille=0.8, label='#24')
        yield 2
        yield from F.L(24, pos='cri')
        gpE('portrait_serieux', label='#25')
        yield 4
        yield from F.L(25)
        gpA('cri', taille=0.75, label='#26')
        D.cam.shake(2.0, 10)
        yield 2
        yield from F.L(26, pos='cri')
        # #27 : Evan baisse la tête
        tous(); EV.face = 1; EV.play('tete_baissee_triste', fps=5, loop='once')
        kit.gros_plan(D, EV, taille=1.0, duree=130, label='#27–28')
        yield 30
        yield from F.L(28, pose='tete_baissee')
        # #29 : silence
        deux(duree=80, label='#29 silence')
        EV.pose('tete_baissee'); AS.pose('neutre')
        yield 70
        gpE('portrait_neutre_sourire', label='#30')
        yield 4
        yield from F.L(30)
        # #31 : il regarde l'école, la cour, les membres encore présents
        tous(); EV.pose('main_visiere'); EV.face = 1
        kit.plan_large(D, 200.0, z=1.7, pieds=0.88, hc=46.0, duree=120, pousse=1.04, label='#31 ce qu\'il veut protéger')
        D.cam.to(120, 'io', cx=-60.0)
        yield 110
        tous(); EV.face = 1; EV.pose('abattu')
        kit.gros_plan(D, EV, taille=1.0, duree=F.duree(32) + 10, label='#32')
        yield 4
        yield from F.L(32)
        gpA('poing_serre', label='#33')
        yield 2
        yield from F.L(33)
        gpE('portrait_poing_determine', label='#34')
        yield 4
        yield from F.L(34)
        # #35 : Ashura ferme les yeux ; souvenir d'Alfa (memoire)
        gpA('dos_trois_quarts', taille=0.85, duree=40, label='#35 il ferme les yeux')
        yield 34
        D.flash(7, alpha=0.9)
        vis = [a for a in D.actors if a.visible]
        for a in vis: a.visible = False
        decor2.pose(D, 'memoire', lumiere='noir')
        AM.warp(-24.0, 0.0); AL.warp(24.0, 0.0); AM.visible = AL.visible = True; AM.look(AL); AL.look(AM)
        son('ambiance/coeur/battement_coeur_lent_01', 0.7, dur=2.6, fi=0.2, fo=0.6)
        kit.plan_a_deux(D, AM, AL, duree=60, pousse=1.04, label='#35 souvenir : Alfa')
        D.mark('souvenir')
        yield 60
        D.flash(7, alpha=0.9)
        AM.visible = AL.visible = False; AM.warp(MEM, 0.0); AL.warp(MEM, 0.0)
        toit()
        for a in vis: a.visible = True
        gpA('dos_trois_quarts', taille=0.85, label='#36')
        yield 8
        yield from F.L(36)
        gpE('portrait_yeux_fermes', label='#37')
        yield 4
        yield from F.L(37)
        # #38 : Evan pose sa main sur son épaule
        tous(); EV.pose('neutre_profil'); AS.pose('neutre'); AS.face = -1
        kit.plan_a_deux(D, EV, AS, duree=110, pousse=1.04, label='#38 la main sur l\'épaule')
        yield 10
        EV.play('marche', fps=6, loop='loop')
        yield from D.move(EV, x=XA - 28, dur=30)
        EV.pose('tend_la_main')
        yield 30
        tous(); kit.champ(D, EV, AS, duree=F.duree(39) + 10, label='#39')
        yield 4
        yield from F.L(39, pose='tend_la_main')
        # #40 : Ashura regarde Luna au loin
        AS.face = 1; AS.pose('dos_trois_quarts')
        tous(); seul(AS)
        kit.plan_large(D, 300.0, z=2.6, pieds=0.86, hc=40.0, duree=100, pousse=1.05, label='#40 Ashura regarde Luna')
        yield 60
        tous(); seul()
        kit.gros_plan(D, LU, taille=0.75, duree=70, pousse=1.04, label='#40 Luna au loin')
        yield 64
        # #41 : il hoche la tête à contrecœur
        gpA('neutre', taille=0.9, duree=110, pousse=1.04, label='#41 il hoche la tête')
        yield 50
        for dy in (-1.4, 1.4, -1.0, 1.0, 0.0):
            AS.y = min(0.0, dy) if dy < 0 else 0.0
            yield 5
        AS.y = 0.0
        yield 30
        gpA('reflexion', label='#42')
        yield 4
        yield from F.L(42)
        gpE('portrait_neutre_sourire', label='#43')
        yield 4
        yield from F.L(43)
        # #44 : Evan commence à s'élever
        tous(); EV.pose('neutre_profil'); EV.warp(XE, 0.0); EV.face = 1; AS.face = -1; AS.pose('neutre')
        kit.plan_a_deux(D, EV, AS, duree=150, pousse=0.96, label='#44 il s\'élève')
        D.mark('musique')
        au = K.aura(D, EV, 'or', intensite=[(0, 0.0), (40, 0.5)])
        son('puissance/charge/aura_01', 0.5, dur=4.0, fi=0.5, fo=1.0)
        EV.play('aura_levitation', fps=6, loop='once')
        y0 = EV.y
        for i in range(1, 61):
            EV.y = y0 + 40.0 * (i / 60.0) ** 1.4
            yield 1
        EV.air = True; EV.shadow = False
        fl = K.flotte(D, EV, amp=1.5, per=80)
        yield 10
        gpA('cri', taille=0.8, label='#45')
        yield 2
        yield from F.L(45, pos='cri')
        # #46 : Evan se retourne
        tous(); EV.face = -1; EV.pose('regarde_par_dessus_epaule', air=True)
        kit.gros_plan(D, EV, taille=1.0, duree=60, label='#46 il se retourne')
        yield 30
        EV.face = 1
        yield 24
        gpA('neutre', label='#47')
        yield 4
        yield from F.L(47)
        tous(); EV.face = 1; EV.pose('portrait_neutre_sourire', air=True)
        gp(EV, taille=0.95, label='#48')
        yield 4
        yield from F.L(48)
        # #49 : énergie dorée, transformation
        EV.pose('charge_poings', air=True)
        tous(); seul(EV)
        kit.gros_plan(D, EV, taille=0.9, duree=110, pousse=1.08, label='#49 l\'énergie dorée')
        K.lache_fx(D, au, fondu=6)
        au = K.aura(D, EV, 'or', intensite=[(0, 0.6), (80, 1.6)], eclairs=2)
        son('puissance/charge/montee_puissance_03', 0.7)
        EV.play('charge_poings_serres', fps=6, loop='once', air=True)
        K.tremble(D, EV, 90, 0.8)
        D.cam.shake(2.5, 90)
        yield 90
        K.blanc(D, dur=20, tenue=6)
        yield 6
        fl.alive = False
        K.lache_fx(D, au, fondu=2)
        EVS.warp(EV.x, EV.y); EVS.face = 1; EVS.air = True; EVS.shadow = False; EVS.visible = True
        EV.visible = False; TOUS[1:2] = []
        if EV in st['caches']: st['caches'].remove(EV)
        F.lie('Evan', EVS)
        au = K.aura(D, EVS, 'or', intensite=1.4, eclairs=3)
        EVS.play('power_up_bras_ecartes', fps=7, loop='once', air=True)
        son('puissance/explosions/explosion_enorme_01', 0.6); son('puissance/teleportation/magie_resonance_02', 0.6)
        D.fx('r_onde', 30, 'under', x=EVS.x, y=EVS.y + 30, r=600, force=0.8, couleur='or')
        D.cam.shake(6.0, 14)
        yield 20
        # #50 : SUPER EVAN
        kit.gros_plan(D, EVS, taille=0.95, duree=90, pousse=1.04, label='#50 SUPER EVAN')
        D.ui('big_text', 70, text='SUPER EVAN', y=H * 0.82, size=124, fill='#ffd24a', stroke=9)
        yield 30
        EVS.pose('vol_immobile', air=True)
        fl2 = K.flotte(D, EVS, amp=1.5, per=80)
        yield 56
        # #51 : il disparaît vers le ciel, traînée dorée
        tous(); AS.face = -1; AS.pose('neutre')
        kit.plan_a_deux(D, EVS, AS, duree=40, label='#51 il décolle')
        yield 10
        fl2.alive = False
        EVS.play('vol_decollage', fps=10, loop='once', air=True)
        son('puissance/teleportation/teleport_envol_01', 0.7)
        y0 = EVS.y
        for i in range(1, 25):
            EVS.y = y0 + 14.0 * i * i / 10.0
            if i > 2: D.fx('r_trainee', 20, 'under', x=EVS.x, y=EVS.y - 30, x2=EVS.x, y2=EVS.y + 20, l=5.0, couleur='or', alpha=0.9)
            yield 1
        EVS.visible = False
        K.lache_fx(D, au, fondu=2)
        # dans le ciel : la traînée dorée
        D.flash(4, alpha=0.4)
        for a in D.actors: a.__dict__['_vis_toit'] = a.visible; a.visible = False
        decor2.pose(D, 'ciel', lumiere=LUM)
        D.bg = dict(D.bg); D.bg['mix'] = (decor2.variante('ciel', 'nuit'), 0.4)
        EVS.warp(0.0, 1200.0); EVS.visible = True; EVS.face = 1
        EVS.play('vol_horizontal', fps=10, loop='loop', air=True)
        EVS.rot = -70.0 if False else 0.0
        kit._coupe(D, 'large', '#51 la traînée dorée', 120.0, 1420.0, 1.6, 1300.0, 110, False, 1.0)
        son('puissance/grondements/passage_puissant_01', 0.6)
        p = None
        for i in range(90):
            u = i / 89
            x = -380 + 900 * u; y = 1200 + 60 * u + 420 * u * u
            EVS.warp(x, y)
            if p: D.fx('r_trainee', 40, 'under', x=p[0], y=p[1], x2=x, y2=y, l=5.0, couleur='or', alpha=0.95)
            D.fx('r_lueur', 3, 'under', x=x, y=y, r=30, couleur='or', intensite=1.0, sol=False)
            p = (x, y)
            yield 1
        EVS.visible = False
        yield 20
        # #52 : Ashura reste immobile, puis retourne au combat
        toit()
        for a in D.actors:
            if a.__dict__.get('_vis_toit'): a.visible = True
        EVS.visible = False; EV.visible = False
        AS.face = 1; AS.pose('dos_trois_quarts')
        gpA('dos_trois_quarts', taille=0.8, duree=110, pousse=1.04, label='#52 Ashura, seul')
        AS.face = 1
        yield 100
        tous(); EV.visible = False; EVS.visible = False
        AS.face = 1; AS.pose('neutre')
        kit.plan_large(D, 220.0, z=2.2, pieds=0.84, hc=40.0, duree=90, pousse=1.03, label='#52 retour au combat')
        yield 20
        K.aura(D, AS, 'or', intensite=1.0)
        AS.play('dash', fps=10, loop='once', air=True); AS.air = True; AS.shadow = False
        son('puissance/teleportation/teleport_whoosh_01', 0.6)
        AS.trail_n = 4; AS.trail_alpha = 0.4
        yield from D.move(AS, x=XF - 80, y=120.0, dur=36, e='in')
        AS.visible = False; AS.trail_n = 0
        yield 34
        D.mark('fin')
        F.fin()
        yield D.N

    D.run(main())
    m = D.marks
    if F0 is not None:
        cles = [(0, -10.0), (max(1, F0 - 30), -10.0), (F0 + 2, -2.0), (D.N, -2.0)]
        if 'souvenir' in m: cles = sorted(cles + [(m['souvenir'] - 5, -10.0), (m['souvenir'] + 4, -16.0), (m['souvenir'] + 56, -16.0), (m['souvenir'] + 70, -10.0)])
        kit.musique(D, musique_s29(F0, D.N), debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.0, cles=cles,
                    credit="« Sad orchestral theme » par Gichco (OpenGameArt, CC0) puis musique fournie par l'utilisateur : "
                           "evan_sacrifice.mp3 (0–17 s, lancée à l'image %d)" % F0)
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée et cale la musique"""
    D = build(240.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    n = fin + 2
    print('  [calage] Evan s\'élève (#44) : image %s ; musique d\'Evan lancée à l\'image %d' % (D.marks.get('musique'), n - int(round(FIN_MUS * 30))))
    return build(n / 30.0, F0=max(0, n - int(round(FIN_MUS * 30))))


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(18, 30))
