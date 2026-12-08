"""s37 — « Le retour à la maison » (#0–56) : comédie. Acte VII.

Lieux : espace (profond, très noir, dernières particules dorées) -> ciel (aube, la descente) -> cour (aube, école en ruine).
  #0      Super Evan flotte, l'aura dorée s'éteint, le dispositif anti-raid se désagrège dans sa main, il redevient bleu.
  #1–12   Evan « dort » allongé dans le vide ; Sasaki arrive en volant mal, son canon en morceaux qui fume ; gags en gros
          plans ; Sasaki lâche les débris du canon (ils dérivent) et attrape Evan par le bras.
  #13     la descente : espace -> ciel à l'aube (Evan pendu au bras de Sasaki).
  #14–21  la cour : les cinq (+ Chann, Darky) lèvent les yeux ; Luna ; Sasaki dépose Evan qui tient debout puis tombe assis ;
          Erzo / Evan ; cri de joie général.
  #22–29  Luna : étreinte, deux claques sur la tête (contact au pixel), engueulade.
  #30–36  Ashura s'approche ; regard silencieux ; poing contre poing.
  #37–43  Erzo ; tout le monde se tourne vers Evan ; interface (« Rôle retiré : Fondateur. ») ; Erzo explose ; fou rire.
  #44–56  Chann et le dispositif ; « Des mois de travail » ; gag final (Luna l'a entendu de loin).
Musique : 09_epilogue_joyeux/happy_endings.mp3 (version « Looping » de Soundimage, bouclée si la scène est plus longue),
elle entre à la descente (#13) ; avant, silence de l'espace (grondement sourd, souffle). Ambiance réelle de l'aube (oiseaux,
vent) dans la cour.

  python3 -I scenes2/s37_retour_maison.py [build | png [images…]]   -> out/film2/s37.mp4
"""
import os, sys, math, glob, subprocess
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
import numpy as np
from engine import kit, film2, decor2, paths
from engine import fx as _fx, fx2 as X2
from engine.gfx import W, H, fill_poly, line_mask_draw
import s33_s36_commun as K

NOM = 's37'
FPS = 30
MUS = 'assets/music/libres/09_epilogue_joyeux/happy_endings.mp3'
CREDIT = ("« Happy Endings » by Eric Matyas www.soundimage.org (Soundimage, attribution DANS la vidéo ; version « Looping », "
          "bouclée sans modification)")
EX, EY = 0.0, 300.0                 # espace : là où Evan flotte (pas de sol)
XE = 24.0                           # cour : là où Sasaki dépose Evan
# cour : le groupe (x, profondeur), tous tournés vers la droite (vers le point d'atterrissage)
PLACES = {'luna': (-52.0, 6.0), 'ashura': (-92.0, 22.0), 'erzo': (-128.0, 4.0), 'ink': (-156.0, 34.0),
          'hanane': (-190.0, 12.0), 'chann': (-222.0, 26.0), 'darky': (-258.0, 40.0)}


# ================================================================================================ effet : le canon détruit
@_fx.fx('r_s37_canon')
def _canon(dst, cam, age, dur, seed, p):
    """CANON DE SASAKI, détruit (même dessin que s16 / s27, casse 1) : bout tordu, acier noirci, fissures, braise.
    p : x, y, ang (degrés, 0 = droite), long, larg, casse 0..1, alpha"""
    z = cam.z
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    x, y = float(p['x']), float(p['y']); a = math.radians(float(p.get('ang', 0.0)))
    Lc, Wc = float(p.get('long', 12.0)), float(p.get('larg', 4.4)); cs = float(p.get('casse', 1.0))
    ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux

    def P(u, v):
        return cam.w2s(x + ux * u + nx * v, y + uy * u + ny * v)
    u0 = Lc * 0.55; b = math.radians(-38.0 * cs); cb, sb = math.cos(b), math.sin(b)

    def Q(u, v):
        du = u - u0
        return P(u0 + du * cb - v * sb, du * sb + v * cb)

    def sale(c):
        return tuple(float(ci * (1.0 - 0.5 * cs) + 22.0 * cs) for ci in c)
    corps = np.array([P(-3.5, -Wc / 2), P(u0 + 0.6, -Wc / 2), P(u0 + 0.6, Wc / 2), P(-3.5, Wc / 2)], np.float32)
    bout = np.array([Q(u0, -Wc * 0.36), Q(Lc, -Wc * 0.36), Q(Lc, Wc * 0.36), Q(u0, Wc * 0.36)], np.float32)
    bague = np.array([P(Lc * 0.2, -Wc / 2), P(Lc * 0.33, -Wc / 2), P(Lc * 0.33, Wc / 2), P(Lc * 0.2, Wc / 2)], np.float32)
    fill_poly(dst, corps, sale((78, 84, 96)), al)
    fill_poly(dst, bout, sale((56, 60, 68)), al)
    fill_poly(dst, bague, sale(tuple(float(v) for v in X2._c3('or'))), al)
    for poly in (corps, bout):
        line_mask_draw(dst, [np.vstack([poly, poly[:1]])], (18, 18, 22), width=max(1.0, 0.24 * z), alpha=0.85 * al, blur=0.0,
                       additive=False)
    fis = [np.array([P(u0 * 0.35, Wc / 2), P(u0 * 0.6, 0.1 * Wc), P(u0 * 0.5, -0.2 * Wc), P(u0 * 0.8, -Wc / 2)], np.float32),
           np.array([P(u0 * 0.9, Wc / 2), P(u0 * 1.05, 0.0)], np.float32)]
    line_mask_draw(dst, fis, (10, 10, 12), width=max(1.0, 0.3 * z), alpha=0.95 * al * cs, blur=0.0, additive=False)
    mx, my = Q(Lc * 0.8, 0.0)
    X2._sglow(dst, mx, my, 2.2 * z, None, X2._c3('orange'), 0.5 * cs * al * (0.6 + 0.4 * math.sin(float(age) * 1.7)), p=1.5)


# ================================================================================================ musique (bouclée)
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_s37(D, f0, cles):
    """happy_endings (version « Looping ») à partir de l'image f0, bouclée jusqu'à la fin de la scène"""
    N = D.N
    nom = 's37_musique_%d_%d.wav' % (f0, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's37_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's37_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        src = _decode(MUS)
        n = int((N - f0) / 30.0 * SR) + SR
        seg = np.vstack([src] * (n // len(src) + 1))[:n].copy()
        k = int(1.5 * SR); seg[:k] *= np.linspace(0, 1, k, dtype=np.float32)[:, None]
        out = np.zeros((int(f0 / 30.0 * SR) + n, 2), np.float32)
        out[int(f0 / 30.0 * SR):] = seg
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=2.5, cles=sorted(cles), credit=CREDIT)


# ================================================================================================ la scène
def build(duree=150.0):
    D, S = kit.scene(duree, vue='r2:espace:profond', lumiere='espace')
    F = film2.Film(D, 37)
    EVS = kit.acteur(D, 'superevan', EX, 1, pose='vol_immobile'); EVS.y = EY; EVS.air = True; EVS.shadow = False
    SA = F.acteur('Sasaki', x=EX + 400, face=-1, pose='vol_neutre'); SA.y = EY + 30; SA.shadow = False
    LU = F.acteur('Luna', x=PLACES['luna'][0], face=1, pose='regarde_en_haut_fixe')
    AS = F.acteur('Ashura', x=PLACES['ashura'][0], face=1, pose='regarde_en_haut')
    ER = F.acteur('Erzo', x=PLACES['erzo'][0], face=1, pose='regarde_en_haut_fixe')
    IN = F.acteur('Ink', x=PLACES['ink'][0], face=1, pose='neutre')
    HA = F.acteur('Hanane', x=PLACES['hanane'][0], face=1, pose='main_en_visiere')
    CH = F.acteur('Chann', x=PLACES['chann'][0], face=1, pose='regarde_en_haut')
    DK = F.acteur('Darky', x=PLACES['darky'][0], face=1, pose='neutre')
    EV = F.acteur('Evan', x=EX, face=1, pose='allonge')          # Evan normal (bleu) : toutes ses répliques
    EV.y = EY; EV.shadow = False
    EV.sh.add_anim('s37_tombe_assis', ['r5_5', 'r5_6', 'r5_7', 'r5_8'], fps=14, loop='once')
    EV.sh.add_anim('s37_se_releve', ['r5_8', 'r5_7', 'r5_6', 'r5_5'], fps=10, loop='once')
    COUR = {'luna': LU, 'ashura': AS, 'erzo': ER, 'ink': IN, 'hanane': HA, 'chann': CH, 'darky': DK}
    for k, a in COUR.items():
        a.d = PLACES[k][1]; a.visible = False
    EV.visible = False

    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    # ---------------------------------------------------------------------------------------- cadrages
    def boite(*acts):
        bs = [kit.bbox(a) for a in acts]
        return min(b[0] for b in bs), max(b[1] for b in bs), min(b[2] for b in bs), max(b[3] for b in bs)

    def cadre(acts, remplir=0.62, cote=0.5, dy=0.0, duree=None, pousse=1.03, plan='deux', label=None, hc=None, zmax=None):
        """cadre l'union des images affichées (sol ou vol) ; dy : décalage vertical (unités monde, + = la caméra monte)"""
        x0, x1, y0, y1 = boite(*acts)
        z = min(remplir * W / max(1.0, x1 - x0), remplir * H / max(1.0, y1 - y0))
        if zmax: z = min(z, zmax)
        cx = (x0 + x1) / 2 - (cote - 0.5) * W / z
        cy = (y0 + y1) / 2 + dy
        kit._coupe(D, plan, label, cx, cy, z, hc if hc is not None else (cy if st['lieu'] != 'cour' else 30.0), duree, True, pousse)

    def gp(a, taille=0.95, cote='auto', tete=0.12, duree=None, pousse=1.03, h=None, label=None, hc=None):
        """gros plan cadré sur l'image AFFICHÉE (perso au sol, en vol ou allongé)"""
        kit._annule_triche(D)
        x0, x1, y0, y1 = kit.bbox(a)
        hh = h or kit.hauteur_debout(a)
        z = taille * H / hh
        sx = (0.36 if a.face > 0 else 0.64) if cote == 'auto' else float(cote)
        cx = (x0 + x1) / 2 - (sx - 0.5) * W / z
        cy = y1 - (0.5 - tete) * H / z
        kit._coupe(D, 'gros', label, cx, cy, z, hc if hc is not None else (a.y + hh * 0.75 if not a.air else cy), duree, True, pousse)
        D.kit['sx_parle'] = sx; D.kit['cadre'] = a

    def montre(*acts):
        for a in [EVS, EV, SA] + list(COUR.values()): a.visible = False
        for a in acts: a.visible = True

    def centre_garde(a, fn):
        """change l'image de a sans que son centre bouge à l'écran"""
        x0, x1, y0, y1 = kit.bbox(a)
        fn()
        u0, u1, v0, v1 = kit.bbox(a)
        a.x += ((x0 + x1) - (u0 + u1)) / 2; a.y += ((y0 + y1) - (v0 + v1)) / 2

    # ---------------------------------------------------------------------------------------- ambiances
    st = dict(lieu='espace', fx=[], amb=[])

    def ambiance_espace():
        while st['lieu'] == 'espace':
            son('puissance/grondements/grondement_fond_01', 0.10, dur=12.0, fi=1.5, fo=1.5)
            son('puissance/vent/souffle_continu_01', 0.06, dur=12.0, fi=1.5, fo=1.5)
            yield 10 * 30

    def ambiance_cour():
        while True:
            son('ambiance/matin/oiseaux_aube_01', 0.30, dur=18.0, fi=1.5, fo=1.5)
            son('ambiance/vent/vent_parc_01', 0.16, dur=18.0, fi=2.0, fo=2.0)
            yield 16 * 30

    def garde(e):
        for q in (e if isinstance(e, (list, tuple)) else [e]):
            q['keep'] = True; st['fx'].append(q)
        return e

    def vide():
        for e in st['fx']:
            e['keep'] = False; D.stop_fx(e, 0)
        st['fx'] = []
        K.coupe_fx(D)

    def fumee_canon(e, n=8):
        """le canon fume et crépite pendant qu'on le voit"""
        def g():
            for k in range(n):
                if e.get('keep') is False: return
                p = dict(x=SA.x - 5.0, y=SA.y - 6.0)
                D.fx('r_poussiere', 40, 'over', x=p['x'], y=p['y'], n=3, taille=3.5, couleur='fumee', dir=90, ouverture=50,
                     vitesse=0.5, montee=0.12, alpha=0.5)
                if k % 3 == 1:
                    D.fx('r_etincelles', 16, 'over', x=p['x'], y=p['y'], n=4, vitesse=1.2, couleur='orange', g=0.0, sol=None, taille=0.7)
                    son('puissance/electricite/ampoule_gresille_01', 0.16, at=SA)
                yield 22
        return D.go(g(), 'fx')

    cles = []

    def mus(db, rampe=15):
        cles.append((D.f, NIV[0])); cles.append((D.f + int(rampe), float(db))); NIV[0] = float(db)
    NIV = [-60.0]

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        tache(ambiance_espace())
        # ======================================================= #0 : Super Evan s'éteint, le dispositif se désagrège
        montre(EVS)
        aur = garde(K.aura(D, EVS, 'or', intensite=[(0, 0.75), (70, 0.55), (120, 0.25), (150, 0.0)], off=(0.0, -15.0), keep=True))
        garde(D.fx('motes', 100000, 'over', n=22, kind='ember', wind=(0.35, -0.25), size=0.55, alpha=0.55,
                   cols=[(140, 210, 255), (90, 200, 255), (200, 240, 255)]))
        garde(D.fx('r_etincelles', 200, 'over', x=EX, y=EY + 4, n=26, vitesse=0.5, couleur='or', g=0.0, sol=None, taille=0.8))
        x0, x1, y0, y1 = kit.bbox(EVS)
        hx, hy = x1 - 4.0, y0 + 0.58 * (y1 - y0)
        dev = garde([D.fx('r_boule', 100000, 'over', attach=EVS, off=(hx - EVS.x, hy - EVS.y), r=2.4, couleur='orange',
                          puissance=0.6, eclairs=1),
                     D.fx('r_lueur', 100000, 'over', attach=EVS, off=(hx - EVS.x, hy - EVS.y), r=10, couleur='orange',
                          intensite=0.6, sol=False, pulsation=0.6)])
        D.flash(10, alpha=0.6)
        cadre([EVS], remplir=0.30, duree=150, pousse=1.08, plan='large', label='#0 Evan flotte dans le vide')
        son('puissance/charge/aura_03', 0.25, dur=4.0, fi=0.3, fo=2.0)
        yield 50
        gp(EVS, taille=0.62, cote=0.5, duree=110, label='#0 le dispositif dans sa main')
        yield 26
        son('puissance/verre/glace_craque_01', 0.45, at=EVS)
        D.fx('r_eclair', 14, 'over', x=hx, y=hy, r=4, n=3, couleur='orange')
        yield 20
        for q in dev: q['keep'] = False; D.stop_fx(q, 3)
        D.fx('r_cristal', 60, 'over', mode='eclats', x=hx, y=hy, n=10, force=0.9, dir=60, ouverture=200, taille=1, sol=None,
             lueur='orange')
        D.fx('r_etincelles', 70, 'over', x=hx, y=hy, n=30, vitesse=0.9, couleur='or', g=0.0, sol=None, taille=0.8)
        D.fx('r_lueur', 20, 'over', x=hx, y=hy, r=16, couleur='or', intensite=0.9, sol=False, fadein=1, fadeout=16)
        son('puissance/verre/eclats_retombent_02', 0.4, at=EVS); son('puissance/teleportation/magie_scintille_03', 0.4)
        yield 40
        # la transformation disparaît
        son('puissance/charge/descente_puissance_02', 0.45)
        cadre([EVS], remplir=0.40, duree=80, pousse=1.04, plan='large', label='#0 il redevient bleu')
        yield 16
        centre_garde(EVS, lambda: EVS.play('retour_forme_normale', fps=5, loop='once', air=False))
        D.flash(8, alpha=0.35)
        yield 40
        for q in aur: q['keep'] = False; D.stop_fx(q, 6)
        yield 20
        # ======================================================= #1 : Evan « dort » dans le vide ; Sasaki arrive
        EV.warp(EX - 6, EY - 4); EV.raw('r5_15'); EV.d = 0.0
        montre(EV)
        fl = K.flotte(D, EV, amp=1.2, per=90)
        SA.warp(EX + 260, EY + 60); SA.visible = True; SA.play('vol_fatigue', fps=6, loop='loop')
        can = garde(D.fx('r_s37_canon', 100000, 'over', attach=SA, off=(-5.0, -6.0), ang=215.0, long=12.0, larg=4.2, casse=1.0))
        fumee_canon(can, n=14)
        kit._coupe(D, 'large', '#1 Sasaki arrive en volant mal', EX + 80, EY + 18, 4.6, EY, 230, True, 1.03)
        son('puissance/vent/souffle_continu_01', 0.18, dur=6.0, fi=0.5, fo=1.0, at=SA)

        def approche():
            x0_, y0_ = SA.x, SA.y
            n = 150
            for i in range(n + 1):
                u = i / n; u = u * u * (3 - 2 * u)
                SA.x = x0_ + (EX + 46 - x0_) * u
                SA.y = y0_ + (EY + 22 - y0_) * u + 5.0 * math.sin(i * 0.11) * (1 - u) - 3.0 * math.sin(i * 0.37) * (1 - u)
                yield 1
        yield from approche()
        SA.play('vol_stationnaire', fps=8, loop='loop')
        yield 10
        # #2–5
        gp(SA, taille=0.66, cote=0.6, label='#2 Sasaki')
        yield 6
        yield from F.L(2)
        gp(EV, taille=0.55, tete=0.30, cote=0.5, label='#3 Evan ne répond pas')
        yield 40                                                     # #3 silence
        gp(SA, taille=0.72, cote=0.6)
        yield 4
        yield from F.L(4)
        gp(EV, taille=0.62, tete=0.30, cote=0.5, pousse=1.05, label='#5 il ouvre un œil')
        yield 22
        EV.raw('r5_12')                                              # #5 un œil s'ouvre
        son('combat/whoosh/whoosh_tissu_03', 0.15, at=EV)
        yield 20
        yield from F.L(6)
        gp(SA, taille=0.8, cote=0.6, pousse=1.06)
        D.cam.shake(6, 10)
        yield from F.L(7, pose='vol_crie', pos='cri', apres='vol_stationnaire')
        SA.play('vol_stationnaire', fps=8, loop='loop')
        cadre([EV, SA], remplir=0.70, label='#8 laisse-moi dormir')
        EV.raw('r5_15')
        yield 6
        yield from F.L(8)
        gp(SA, taille=0.8, cote=0.6, pousse=1.06)
        D.cam.shake(8, 12)
        yield from F.L(9, pose='vol_crie', pos='cri', apres='vol_stationnaire')
        SA.play('vol_stationnaire', fps=8, loop='loop')
        gp(EV, taille=0.62, tete=0.30, cote=0.5, label='#10 Et ?')
        EV.raw('r5_12')
        yield 8
        yield from F.L(10, pause=26)                                 # silence gêné après « Et ? »
        # #11 : Sasaki soupire, lâche les débris du canon, saisit Evan par le bras
        cadre([EV, SA], remplir=0.62, label='#11 il le saisit par le bras')
        SA.pose('vol_fatigue', 0)
        son('puissance/vent/souffle_continu_01', 0.12, dur=1.4, fi=0.2, fo=0.6, at=SA)
        yield 34
        can['keep'] = False
        cx_, cy_ = SA.x - 5.0, SA.y - 6.0
        D.stop_fx(can, 0)
        lache = D.fx('r_s37_canon', 400, 'over', x=cx_, y=cy_, ang=215.0, long=12.0, larg=4.2, casse=1.0)
        garde(lache)

        def derive():
            for i in range(400):
                D.fx_set(lache, x=cx_ + 0.12 * i, y=cy_ - 0.18 * i, ang=215.0 + 0.6 * i)
                yield 1
        D.go(derive(), 'fx')
        son('combat/metal/metal_leger_02', 0.35, at=SA)
        yield 16
        # Evan pendu au bras de Sasaki (Sasaki au-dessus, mains vers le bas)
        fl.alive = False

        EV.face = 1
        centre_garde(EV, lambda: EV.pose('tombe_bras_ecartes', 0, air=True))
        EV.y += 8.0
        SA.face = -1; SA.play('vol_mains_vers_le_bas', fps=7, loop='loop')
        e0, e1, f0, f1 = kit.bbox(EV)
        s0, s1, t0, t1 = kit.bbox(SA)
        SA.x += (e1 - 2.0) - (s0 + 0.42 * (s1 - s0)); SA.y += (f0 + 0.62 * (f1 - f0)) - (t0 + 3.0)
        st['off'] = (SA.x - EV.x, SA.y - EV.y)
        son('combat/whoosh/whoosh_tissu_02', 0.4, at=EV)
        cadre([EV, SA], remplir=0.62, label='#12 Viens, abruti.')
        yield 8
        yield from F.L(12, cadre=None)

        def suit():
            while st.get('porte'):
                EV.x = SA.x - st['off'][0]; EV.y = SA.y - st['off'][1]
                yield 1
        st['porte'] = True
        D.go(suit(), 'fx')
        # ======================================================= #13 : ils redescendent (espace -> ciel)
        D.mark('mus')
        mus(-4.0, 30)
        cadre([EV, SA], remplir=0.35, label='#13 ils redescendent', duree=70)
        yield from D.move(SA, x=SA.x - 150, y=SA.y - 160, dur=60, e='in')
        st['lieu'] = 'ciel'; fl.alive = False
        vide()
        decor2.pose(D, 'ciel', lumiere='aube')
        SA.warp(260.0, 700.0); SA.trail_n = 3
        kit._coupe(D, 'large', '#13 la descente dans le ciel de l\'aube', 200.0, 660.0, 3.0, 660.0, 150, True, 1.0)
        D.cam.to(150, 'io', cx=-120.0, cy=320.0)
        son('combat/whoosh/dash_rapide_02', 0.3, at=SA)
        son('ambiance/vent/vent_fort_village_01', 0.22, dur=5.0, fi=0.5, fo=1.5)
        yield from D.move(SA, x=-140.0, y=280.0, dur=150, e='io')
        SA.trail_n = 0
        # ======================================================= #14 : la cour à l'aube ; ils les voient arriver
        st['lieu'] = 'cour'
        vide()
        decor2.pose(D, 'cour', lumiere='aube', etat='ruine')
        tache(ambiance_cour())
        montre(*COUR.values())
        SA.warp(XE + 40 + st['off'][0], 215.0 + st['off'][1]); SA.visible = True; EV.visible = True
        kit._coupe(D, 'groupe', '#14 ils lèvent les yeux', -120.0, 118.0, 4.2, 20.0, 160, True, 1.02)
        tache(D.move(SA, x=XE + 26 + st['off'][0], y=150.0 + st['off'][1], dur=66, e='lin'))
        yield 66
        gp(LU, taille=0.95, label='#15 Luna')
        yield 4
        yield from F.L(15, pose='crie_bras_leve', pos='cri', apres='regarde_en_haut_fixe')
        # #16 : Sasaki dépose Evan, qui tient debout puis tombe assis
        montre(*COUR.values()); SA.visible = EV.visible = True
        SA.warp(XE + 30 + st['off'][0], 120.0 + st['off'][1])
        kit._coupe(D, 'large', '#16 l\'atterrissage', XE - 30, 70.0, 4.2, 30.0, 200, True, 1.02)
        son('puissance/vent/souffle_continu_01', 0.2, dur=2.6, fi=0.3, fo=0.8, at=SA)
        yield from D.move(SA, x=XE + st['off'][0], y=st['off'][1] + 17.0, dur=60, e='out')
        st['porte'] = False
        EV.shadow = True; SA.shadow = True
        centre_garde(EV, lambda: EV.pose('blesse_debout', 0, False))
        EV.face = -1
        tache(D.move(EV, y=0.0, dur=5, e='in'))
        SA.play('vol_stationnaire', fps=8, loop='loop')
        son('combat/pas/atterrissage_beton_01', 0.4, at=EV)
        yield from D.move(SA, x=XE + 46, y=SA.y + 6, dur=14, e='io')
        centre_garde(SA, lambda: SA.play('se_pose', fps=8, loop='once', air=False))
        yield from D.move(SA, y=0.0, dur=6, e='in')
        son('combat/pas/atterrissage_beton_02', 0.3, at=SA)
        D.fx('r_poussiere', 30, 'under', x=XE, y=0, n=6, taille=5, couleur='beton', alpha=0.5)
        for a in COUR.values():
            a.face = 1
        LU.pose('neutre_bras_croises'); ER.pose('neutre_3_4_calme'); AS.pose('neutre'); HA.pose('neutre_poings_sur_hanches')
        CH.pose('neutre'); IN.pose('neutre'); DK.pose('neutre')
        yield 20
        kit.plan_groupe(D, *COUR.values(), EV, SA, duree=120, label='#16 il tient debout…')
        K.tremble(D, EV, 70, amp=0.5)
        SA.pose('epuise_plie_en_deux')
        yield 74
        EV.play('s37_tombe_assis', loop='once')
        yield 4
        son('combat/chutes/chute_corps_sol_02', 0.5, at=EV)
        D.fx('r_poussiere', 34, 'under', x=XE, y=0, n=8, taille=6, couleur='beton', alpha=0.55)
        yield 30
        # #17–20
        kit.champ(D, ER, EV, label='#17 Erzo')
        yield 4
        yield from F.L(17, pose='main_a_la_joue_dubitatif')
        gp(EV, taille=0.8, tete=0.22, label='#18 Evan assis')
        yield 4
        yield from F.L(18, pose='assis_sol')
        kit.champ(D, ER, EV)
        yield 4
        yield from F.L(19, pose='parle_bouche_ouverte')
        gp(EV, taille=0.8, tete=0.22)
        yield 4
        yield from F.L(20)
        # #21 : immense cri de joie
        mus(-3.0, 8)
        kit.plan_groupe(D, *COUR.values(), EV, SA, duree=110, label='#21 cri de joie')
        D.cam.shake(5, 14)
        son('ambiance/foule_reactions/acclamations_ados_01', 0.55, dur=4.0, fo=1.5)
        ER.play('celebration_poing_leve', fps=9, loop='once'); HA.play('victoire', fps=4, loop='once')
        CH.play('joie_face', fps=9, loop='once'); DK.pose('poing_leve'); IN.pose('mains_ouvertes')
        AS.pose('face_camera'); LU.pose('surprise_de_face'); SA.play('saute_de_joie_de_face', fps=10, loop='once')
        yield 30
        EV.play('s37_se_releve', loop='once')
        yield 54
        EV.pose('neutre_profil')
        mus(-9.0, 30)
        # ======================================================= #22–29 : Luna
        LU.face = 1; LU.play('court', fps=14, loop='loop')
        son('ambiance/pas/course_baskets_beton_01', 0.3, at=LU, dur=0.9, fo=0.2)
        yield from D.move(LU, x=XE - 26.0, dur=18, e='out')
        LU.pose('calin')
        x0, x1, _, _ = kit.bbox(LU); e0, e1, _, _ = kit.bbox(EV)
        LU.x += (e0 + 7.0) - x1
        son('combat/whoosh/whoosh_tissu_01', 0.3, at=LU)
        EV.pose('surprise')
        kit.plan_a_deux(D, LU, EV, duree=90, label='#22 l\'étreinte')
        yield 60
        # première claque
        LU.pose('main_levee'); LU.d = -3.0
        x0, x1, _, _ = kit.bbox(LU); e0, e1, ey0, ey1 = kit.bbox(EV)
        LU.x += (e0 + 0.45 * (e1 - e0)) - x1 + 4.0
        yield 10
        LU.x += 2.0
        son('combat/coups/claque_legere_02', 0.8, at=EV)
        D.fx('r_choc', 10, 'over', x=e0 + 0.5 * (e1 - e0), y=ey1 - 3, force=0.15, couleur='blanc', etincelles=3)
        EV.pose('main_sur_la_tete'); EV.jit = 0.0
        D.cam.shake(4, 6)
        yield 6
        yield 6
        LU.d = 0.0; LU.pose('neutre_bras_croises')
        kit.champ(D, EV, LU, label='#23 AÏE')
        yield from F.L(23, pos='cri')
        kit.champ(D, LU, EV, label='#24 Luna')
        yield 4
        yield from F.L(24, pose='pointe_du_doigt')
        kit.champ(D, EV, LU)
        yield 2
        yield from F.L(25, geste='nerveux_goutte_proteste', fps=14, pause=0)
        # #26 : deuxième claque (coupe la phrase)
        kit.plan_a_deux(D, LU, EV, duree=60, label='#26 deuxième claque')
        LU.pose('main_levee'); LU.d = -3.0
        x0, x1, _, _ = kit.bbox(LU); e0, e1, ey0, ey1 = kit.bbox(EV)
        LU.x += (e0 + 0.45 * (e1 - e0)) - x1 + 4.0
        yield 6
        LU.x += 2.0
        son('combat/coups/claque_03', 0.8, at=EV)
        D.fx('r_choc', 10, 'over', x=e0 + 0.5 * (e1 - e0), y=ey1 - 3, force=0.18, couleur='blanc', etincelles=3)
        EV.pose('main_sur_la_tete')
        D.cam.shake(5, 6)
        yield 14
        LU.d = 0.0; LU.pose('neutre_bras_croises')
        yield 10
        kit.champ(D, LU, EV, label='#27')
        yield 2
        yield from F.L(27, pose='pointe_du_doigt')
        kit.champ(D, EV, LU, label='#28')
        yield 2
        yield from F.L(28, geste='nerveux_goutte_proteste', fps=10, apres='nerveux')
        kit.champ(D, LU, EV, taille=1.0, pousse=1.06, label='#29 Luna hurle')
        D.cam.shake(9, 12)
        yield from F.L(29, pose='hurle_de_rage', pos='cri', apres='bras_croises_agacee')
        # Luna s'écarte
        EV.pose('neutre_profil')
        LU.x -= 30.0; LU.d = 14.0; LU.pose('bras_croises_agacee')
        # ======================================================= #30–36 : Ashura
        kit.plan_a_deux(D, AS, EV, duree=110, label='#30 Ashura s\'approche')
        AS.face = 1; AS.play('court', fps=10, loop='loop')
        yield from D.move(AS, x=XE - 40.0, dur=26, e='lin')
        AS.d = 0.0
        AS.play('freine', fps=12, loop='once')
        yield 12
        AS.pose('neutre')
        yield 10
        # #31 : ils se regardent quelques secondes (silence)
        mus(-13.0, 20)
        kit.champ(D, AS, EV, label='#31 ils se regardent', duree=60)
        yield 44
        kit.champ(D, EV, AS, duree=60)
        yield 44
        kit.champ(D, AS, EV)
        yield 4
        yield from F.L(32, pose='bras_croises')
        kit.champ(D, EV, AS)
        yield 4
        yield from F.L(33, pose='haussement_epaules')
        # #34 : poing contre poing
        mus(-9.0, 20)
        EV.pose('neutre_profil'); AS.pose('neutre')
        kit.plan_a_deux(D, AS, EV, duree=90, label='#34 poing contre poing')
        yield 14
        AS.pose('trois_quarts_gauche')
        yield 14
        EV.raw('r28_3')
        a0, a1, _, _ = kit.bbox(AS); e0, e1, _, _ = kit.bbox(EV)
        xc = EV.x + (a1 - 1.0) - e0
        EV.x = xc + 5.0
        yield from D.move(EV, x=xc, dur=8, e='out')
        son('combat/coups/claque_poignet_01', 0.55, at=EV)
        a0, a1, ay0, ay1 = kit.bbox(AS)
        D.fx('r_etincelles', 18, 'over', x=a1 - 1.0, y=ay0 + 0.55 * (ay1 - ay0), n=8, vitesse=1.6, couleur='or', g=0.05, sol=0)
        D.fx('r_lueur', 14, 'over', x=a1 - 1.0, y=ay0 + 0.55 * (ay1 - ay0), r=10, couleur='or', intensite=0.6, sol=False)
        yield 36
        kit.champ(D, AS, EV, label='#35')
        yield 2
        yield from F.L(35)
        kit.champ(D, EV, AS)
        yield 2
        yield from F.L(36, pose='pouce_leve', apres='neutre_profil')
        AS.pose('neutre')
        # ======================================================= #37–43 : Erzo ; l'interface ; fou rire
        AS.x -= 8.0; AS.d = 16.0
        ER.face = 1; ER.play('marche', fps=8, loop='loop')
        kit.plan_groupe(D, ER, AS, EV, duree=100, label='#37 Erzo rejoint le groupe')
        yield from D.move(ER, x=XE - 46.0, dur=40, e='lin')
        ER.d = 2.0; ER.pose('neutre_3_4_calme')
        yield 8
        kit.champ(D, ER, EV, label='#38')
        yield 2
        yield from F.L(38, pose='explique_bras_ouverts')
        # #39 : tout le monde se tourne vers Evan
        LU.x = XE - 64.0; LU.d = 26.0; IN.x = XE - 96.0; IN.d = 34.0; HA.x = XE - 120.0; HA.d = 22.0
        CH.x = XE - 150.0; CH.d = 30.0; DK.x = XE - 180.0; DK.d = 44.0
        SA.x = XE + 40.0; SA.d = 12.0; SA.face = -1; SA.pose('neutre_profil')
        for a in (LU, IN, HA, CH, DK, ER, AS): a.face = 1
        LU.pose('neutre_bras_croises'); IN.pose('regard_camera'); HA.pose('regard_en_coin'); CH.pose('neutre'); DK.pose('neutre')
        kit.plan_groupe(D, *COUR.values(), EV, SA, duree=70, label='#39 tous se tournent vers Evan')
        yield 50
        # #40–41 : l'interface
        kit.champ(D, EV, ER, label='#40 il ouvre son interface')
        EV.pose('tend_la_main')
        e0, e1, ey0, ey1 = kit.bbox(EV)
        son('tech/clavier/bouton_interface_03', 0.6)
        decor2.lumiere(D, e0 + 2, ey0 + 0.6 * (ey1 - ey0), couleur='#8fc4ff', intensite=0.7, rayon=60, dur=120)
        D.fx('r_lueur', 120, 'over', x=e0 - 4, y=ey0 + 0.6 * (ey1 - ey0), r=18, couleur='cyan', intensite=0.55, sol=False)
        yield 12
        n41 = F.carte(41, style='alerte', pos='centre', son='tech/bips/acces_refuse_buzzer_02', scale=1.35)
        yield n41 - 20
        EV.pose('gene')
        yield 16
        kit.champ(D, ER, EV, taille=1.0, pousse=1.07, label='#42 Erzo explose')
        D.cam.shake(10, 14)
        yield from F.L(42, pose='colere_garde_face', pos='cri')
        # #43 : fou rire général
        mus(-5.0, 10)
        kit.plan_groupe(D, *COUR.values(), EV, SA, duree=100, label='#43 fou rire')
        son('ambiance/rires/gloussements_groupe_01', 0.6, dur=3.5, fo=1.0)
        EV.play('rire', fps=5, loop='loop'); LU.pose('rire_tete_renversee'); DK.play('rire', fps=6, loop='once')
        HA.pose('victoire_cornes_du_diable'); SA.pose('de_face_joie'); IN.pose('mains_ouvertes'); AS.pose('face_camera')
        CH.pose('joie_face'); ER.pose('blase_yeux_mi_clos')
        yield 72
        EV.pose('rire')
        yield 8
        mus(-10.0, 30)
        # ======================================================= #44–56 : Chann et le dispositif
        CH.face = 1; CH.play('marche', fps=9, loop='loop'); CH.d = 0.0
        ER.x -= 16.0; ER.d = 14.0; ER.pose('neutre_3_4_calme')
        AS.pose('neutre'); LU.pose('neutre_bras_croises'); HA.pose('neutre_poings_sur_hanches'); IN.pose('neutre')
        SA.pose('neutre_profil'); DK.pose('neutre')
        EV.pose('neutre_profil')
        CH.x = XE - 110.0
        AS.x = XE - 118.0; AS.d = 26.0; LU.x = XE - 140.0; LU.d = 34.0; ER.x = XE - 84.0; ER.d = 20.0
        IN.x = XE - 170.0; IN.d = 40.0; HA.x = XE - 196.0; HA.d = 30.0; DK.x = XE - 226.0; DK.d = 46.0
        SA.x = XE + 52.0; SA.d = 18.0
        kit.plan_a_deux(D, CH, EV, duree=120, label='#44 Chann arrive')
        yield from D.move(CH, x=XE - 30.0, dur=50, e='lin')
        CH.pose('neutre')
        yield 8
        kit.champ(D, CH, EV, label='#45')
        yield 2
        yield from F.L(45, pose='main_tendue')
        kit.champ(D, EV, CH, label='#46 …')
        yield 2
        yield from F.L(46, pose='gene', pause=18)
        kit.champ(D, CH, EV)
        yield 2
        yield from F.L(47, pose='doigt_leve')
        kit.champ(D, EV, CH)
        yield 2
        yield from F.L(48, geste='leve_l_index_explique', fps=10, apres='index_en_l_air')
        kit.champ(D, CH, EV, taille=1.0, pousse=1.06, label='#49 EVAN.')
        D.cam.shake(7, 10)
        yield from F.L(49, pose='choc', pos='cri')
        kit.champ(D, EV, CH, label='#50 un meilleur monde')
        yield 2
        yield from F.L(50, pose='regarde_en_l_air', pause=16)
        kit.champ(D, CH, EV, label='#51 Chann ferme les yeux')
        CH.pose('triste')
        yield 40
        yield from F.L(52, pause=16)
        ER.x = XE - 62.0; ER.d = 6.0
        kit.champ(D, ER, EV, label='#53')
        yield 2
        yield from F.L(53, pose='main_a_la_joue_dubitatif')
        kit.champ(D, CH, EV, taille=1.02, pousse=1.08, label='#54 Chann hurle')
        D.cam.shake(12, 16)
        mus(-7.0, 8)
        yield from F.L(54, geste='ordonne_pointe', fps=12, pos='cri', apres='pointe')
        ER.pose('facepalm')
        # #55 : Evan, à part, à mi-voix ; #56 : Luna l'a entendu (de loin)
        mus(-12.0, 12)
        LU.x = XE - 230.0; LU.d = 30.0; LU.face = 1; HA.x = XE - 262.0; HA.d = 34.0; HA.face = 1
        EV.face = 1; CH.x = XE - 52.0
        gp(EV, taille=1.0, label='#55 à mi-voix')
        yield 6
        yield from F.L(55, pose='rire_narquois', vol=0.55, pause=6)
        D.cam.shake(10, 14)
        gp(LU, taille=0.9, label='#56 Luna, de loin')
        yield from F.L(56, pose='engueule_pointe_droite', pos='cri', apres='bras_croises_regard_noir')
        EV.face = -1; EV.pose('choque_face')
        mus(-3.0, 20)
        # fin : plan large, l'aube sur la cour en ruine
        montre(*COUR.values()); EV.visible = SA.visible = True
        ER.pose('blase_yeux_mi_clos')
        kit.plan_large(D, XE - 100.0, z=3.5, pieds=0.84, hc=30.0, duree=170, pousse=1.0, label='fin : la cour à l\'aube')
        D.cam.to(170, 'io', z=2.4, cy=D.cam.cy + 40)
        son('ambiance/rires/gloussements_groupe_01', 0.35, dur=3.0, fi=0.4, fo=1.2)
        yield 150
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    m = D.marks
    if 'mus' in m:
        f0 = m['mus']
        musique_s37(D, f0, [(0, -60.0)] + [(f, db) for f, db in cles if f >= f0])
    return D


def build_juste():
    D = build(170.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(14, 30))
