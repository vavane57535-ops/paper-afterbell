"""s05 « Une mauvaise nouvelle » (film 2, acte II) — battements #0 à #33.
Salle de réunion de l'école FPE, fin d'après-midi tendu (décor r2 `reunion`, lumière int_soir). Evan et Ashura réapparaissent
(Chaos Control de la fin de s04 : lumière blanche, Evan court encore en portant Ashura) ; Ashura tombe, Evan s'effondre assis ;
la nouvelle : Chronox est revenu, le serveur Undertale n'existe plus (recherche sans résultat, interface) ; intermède comique
(Erzo au chômage, Darky, Sasaki, Hanane) ; bruit métallique dehors, le voyant d'Itsu passe du rouge au blanc une seconde,
« Attendez... », alerte INTRUSION DÉTECTÉE (raccord avec s06 : Metallix dans le cratère de la cour).

Musique : « Security Breach » (Soundimage) en DEUX extraits (morceau homogène, 51 s utiles) : de la révélation (#9) à
l'entrée d'Erzo (#17, l'intermède comique se joue sans musique), puis du bruit métallique (#29) à la fin.
Effets propres : écran holographique du poste de Chann (r_s05_ecran), fenêtre de recherche (interface s05_recherche).

  python3 -I scenes2/s05_mauvaise_nouvelle.py build | png [images…] | (rien) -> out/film2/s05.mp4
"""
import os, sys, math, glob
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, ui, paths, sprites
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly
from engine.director import ease
from engine.moves import sgn

NOM = 's05'
MUSIQUE = 'assets/music/libres/03_tension_intrusion/security_breach.mp3'
MUS_DEBUT = 2.6                        # la musique commence vraiment à 2,5 s ; queue de fin à partir de 54 s
MUS_UTILE = 51.0
CREDIT_MUS = ("« Security Breach » by Eric Matyas www.soundimage.org — Soundimage International Public License "
              "(attribution obligatoire DANS la vidéo : carton de fin) — https://soundimage.org/attribution-info/")
# voyant d'Itsu = centre de l'emblème du torse (mesuré sur la planche itsu, coordonnées dans la boîte)
sprites.CORE[('itsu', 'r57_0')] = (18.5, 23.0)
sprites.CORE[('itsu', 'r57_1')] = (20.0, 17.5)


# ================================================================================================ effets et interface
@_fx.fx('r_s05_ecran')
def _ecran(dst, cam, age, dur, seed, p):
    """ÉCRAN HOLOGRAPHIQUE du poste de Chann : panneau translucide, lignes de données qui défilent. p : x, y (centre), w, h,
    couleur, defile, alpha"""
    age = float(age); z = cam.z
    al = float(p.get('alpha', 1.0)) * X2._env(age, dur, 6.0, 5.0) * (0.9 + 0.1 * math.sin(age * 1.7))
    if al <= 0.02: return
    x, y, w, h = float(p['x']), float(p['y']), float(p.get('w', 26.0)), float(p.get('h', 16.0))
    col = X2._c3(p.get('couleur', 'cyan')); c = tuple(float(v) for v in col)
    x0, y0 = cam.w2s(x - w / 2, y + h / 2); x1, y1 = cam.w2s(x + w / 2, y - h / 2)
    rect = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.75, (y1 - y0) * 0.9, col, 0.20 * al, p=1.4)
    fill_poly(dst, rect, c, 0.16 * al, additive=True)
    line_mask_draw(dst, [np.vstack([rect, rect[:1]])], c, width=max(1.5, 0.32 * z), alpha=0.85 * al, blur=1.0)
    vit = float(p.get('defile', 1.0)); segs = []
    for i in range(7):
        v = (i / 7.0 + age * 0.012 * vit) % 1.0
        yy = y0 + (y1 - y0) * (0.12 + 0.76 * v)
        ln = 0.25 + 0.6 * ((i * 37 + int(age * 0.05 * vit + i)) % 7) / 7.0
        segs.append(np.array([(x0 + (x1 - x0) * 0.08, yy), (x0 + (x1 - x0) * (0.08 + 0.8 * ln), yy)], np.float32))
    line_mask_draw(dst, segs, c, width=max(1.0, 0.2 * z), alpha=0.75 * al, blur=0.0)


RECH = dict(tape=6, fin_tape=30, resultat=50, liens=84)       # étapes de la fenêtre de recherche (images depuis l'apparition)


def recherche_ui(dst, f, p):
    """FENÊTRE DE RECHERCHE (#13) : « Undertale » tapé lettre à lettre, recherche, « Aucun résultat. », puis les anciens liens
    d'invitation barrés « INVALIDE ». Textes du script (didascalie #13) ; le reste = habillage d'interface sans marque."""
    t = p['t']; dur = p.get('dur', 150)
    k = min(ease(min(1.0, (t + 1) / 8.0), 'out3'), ease(min(1.0, max(0.0, (dur - t) / 8.0)), 'out'))
    if k <= 0.01: return
    K = ui.KIT
    w, h = 1040.0, 560.0
    x0 = (ui.W - w) / 2; y0 = (ui.H - h) / 2 - 40 + (1 - k) * -26; x1, y1 = x0 + w, y0 + h
    fill_poly(dst, ui.rrect(x0 + 8, y0 + 12, x1 + 8, y1 + 12, 26), (0, 0, 0), 0.42 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y1, 26), ui.hexc(K['card']), 0.96 * k)
    ui.put_text(dst, 'RECHERCHER UN SERVEUR', x0 + 44, y0 + 30, 'montbold', 30, K['muted'], alpha=k, spacing=2)
    fy0, fy1 = y0 + 84, y0 + 172
    fill_poly(dst, ui.rrect(x0 + 40, fy0, x1 - 40, fy1, 16), ui.hexc(K['bg']), 0.95 * k)
    cx, cy, r = x0 + 92, (fy0 + fy1) / 2 - 4, 17                      # loupe
    ang = np.linspace(0, 2 * math.pi, 28)
    circ = np.stack([cx + r * np.cos(ang), cy + r * np.sin(ang)], 1).astype(np.float32)
    line_mask_draw(dst, [circ, np.array([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.55, cy + r * 1.55)], np.float32)],
                   ui.hexc(K['muted']), width=5, alpha=k, blur=0.0, additive=False)
    mot = 'Undertale'
    n = max(0, min(len(mot), int((t - RECH['tape']) / 2.4) + 1)) if t >= RECH['tape'] else 0
    ui.put_text(dst, mot[:n], x0 + 136, fy0 + 18, 'monts', 50, K['text'], alpha=k)
    if t < RECH['resultat'] and (t // 8) % 2 == 0:                     # curseur
        cxx = x0 + 140 + ui.text_w(mot[:n], 'monts', 50)
        fill_poly(dst, np.array([(cxx, fy0 + 20), (cxx + 4, fy0 + 20), (cxx + 4, fy1 - 20), (cxx, fy1 - 20)], np.float32),
                  ui.hexc(K['text']), k)
    yy = fy1 + 40
    if RECH['fin_tape'] <= t < RECH['resultat']:                        # recherche en cours : trois points
        for i in range(3):
            a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin((t - RECH['fin_tape']) * 0.45 - i * 1.1))
            pc = np.stack([x0 + 70 + i * 34 + 9 * np.cos(ang), yy + 26 + 9 * np.sin(ang)], 1).astype(np.float32)
            fill_poly(dst, pc, ui.hexc(K['muted']), a * k)
    elif t >= RECH['resultat']:
        kr = k * ease(min(1.0, (t - RECH['resultat'] + 1) / 5.0), 'out3')
        ui.put_text(dst, 'Aucun résultat.', x0 + 52, yy, 'mont', 54, K['red'], alpha=kr)
    if t >= RECH['liens']:
        kl = k * ease(min(1.0, (t - RECH['liens'] + 1) / 6.0), 'out3')
        ys = yy + 92
        line_mask_draw(dst, [np.array([(x0 + 44, ys), (x1 - 44, ys)], np.float32)], (90, 86, 82), width=2, alpha=kl, blur=0.0,
                       additive=False)
        ui.put_text(dst, "Les anciens liens d'invitation sont invalides.", x0 + 52, ys + 22, 'monts', 38, K['text'], alpha=kl)
        for i in range(2):
            ki = k * ease(min(1.0, max(0.0, (t - RECH['liens'] - 8 - 7 * i) / 6.0)), 'out3')
            if ki <= 0.01: continue
            ry = ys + 92 + i * 74
            fill_poly(dst, ui.rrect(x0 + 44, ry, x1 - 44, ry + 60, 12), ui.hexc(K['card2']), 0.95 * ki)
            lab = "Lien d'invitation — Undertale"
            ui.put_text(dst, lab, x0 + 70, ry + 13, 'monts', 32, K['muted'], alpha=ki)
            lw = ui.text_w(lab, 'monts', 32)
            line_mask_draw(dst, [np.array([(x0 + 66, ry + 32), (x0 + 74 + lw, ry + 32)], np.float32)], ui.hexc(K['muted']),
                           width=3, alpha=ki, blur=0.0, additive=False)
            bw = ui.text_w('INVALIDE', 'montbold', 26) + 32
            fill_poly(dst, ui.rrect(x1 - 70 - bw, ry + 12, x1 - 70, ry + 48, 10), ui.hexc(K['red']), ki)
            ui.put_text(dst, 'INVALIDE', x1 - 70 - bw + 16, ry + 16, 'montbold', 26, '#ffffff', alpha=ki, spacing=1)


ui.UI['s05_recherche'] = recherche_ui


def musique_en_deux(D, a0, a1, b0, b1):
    """« Security Breach » en deux extraits : A aux images a0..a1 (fondu de sortie inclus), B aux images b0..b1 (le morceau
    reprend là où A s'est arrêté). -> chemin du .wav composé (work/s05/), calé image 0 = début de la scène"""
    import soundfile as sf
    sr = 48000
    src, _ = sf.read(kit._musique_48k(MUSIQUE), dtype='float32', always_2d=True)
    la, lb = int((a1 - a0) / 30.0 * sr), int((b1 - b0) / 30.0 * sr)
    s0 = int(MUS_DEBUT * sr)
    if (la + lb) / sr > MUS_UTILE: kit.avertir(D, f'musique : {(la + lb) / sr:.1f} s demandées pour {MUS_UTILE:.0f} s utiles')
    A = src[s0:s0 + la].copy(); B = src[s0 + la:s0 + la + lb].copy()

    def fondus(x, fi, fo):
        n = len(x); i = np.arange(n, dtype=np.float32)
        g = np.clip(i / max(1.0, fi * sr), 0, 1) * np.clip((n - i) / max(1.0, fo * sr), 0, 1)
        return x * g[:, None]
    A = fondus(A, 2.5, 3.0); B = fondus(B, 0.25, 1.2)
    n = int((D.N + 60) / 30.0 * sr)
    out = np.zeros((n, 2), np.float32)
    for seg, f0 in ((A, a0), (B, b0)):
        i0 = int(f0 / 30.0 * sr); m = max(0, min(len(seg), n - i0))
        out[i0:i0 + m] += seg[:m]
    d = os.path.join(paths.ROOT, 'work', 's05'); os.makedirs(d, exist_ok=True)
    nom = 'security_breach_s05_%d_%d_%d_%d_n%d' % (a0, a1, b0, b1, D.N)
    p = os.path.join(d, nom + '.wav')
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(d, 'security_breach_s05_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 'security_breach_s05_*_48k.wav')):
            os.remove(old)
        sf.write(p, out, sr, subtype='FLOAT')
    return p


# ================================================================================================ la scène
def build(duree=130.0):
    D, S = kit.scene(duree, vue='r2:reunion', lumiere='int_soir')
    F = film2.Film(D, 5)
    Ch = F.acteur('Chann', x=-470.0, face=-1, pose='neutre')
    L = F.acteur('Luna', x=-360.0, face=1, pose='neutre_bras_croises')
    K = F.acteur('Ink', x=-285.0, face=1, pose='regard_camera')
    E = F.acteur('Evan', x=-245.0, face=1, pose='neutre_profil')
    A = F.acteur('Ashura', x=-236.0, face=1, d=6.0, pose='neutre')
    It = F.acteur('Itsu', x=620.0, face=-1, d=50.0, pose='eteint_profil')
    R = F.acteur('Erzo', x=560.0, face=-1, pose='neutre_3_4_calme')
    Dk = F.acteur('Darky', x=600.0, face=-1, pose='neutre')
    T = F.acteur('Sasaki', x=600.0, face=-1, d=-12.0, pose='neutre_profil')
    H = F.acteur('Hanane', x=600.0, face=-1, d=8.0, pose='neutre_poings_sur_hanches')
    for a in (E, A, R, Dk, T, H): a.visible = False
    It.core = dict(amt=0.7, color='#ff2a1a', r=2.0, spill=0.3)        # voyant rouge : Itsu est désactivé
    etat = dict(alarme=0.0)

    # ---------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def gp(a, taille=None, tete=0.11, **kw):
        """gros plan cadré sur l'image AFFICHÉE (assis, allongé, ou grand portrait d'Evan compris)"""
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = ((taille or 1.0) * ui.H / hb) if hb > 1.45 * h else ((taille or 1.15) * ui.H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / ui.H, **kw)

    def marche(a, x1, anim='marche', vit=2.2, fps=None, fin=None):
        a.visible = True; a.face = sgn(x1 - a.x) or a.face
        a.play(anim, fps=fps, loop='loop')
        yield from D.move(a, x=x1, dur=max(2, int(abs(x1 - a.x) / vit)), e='lin')
        if fin: a.pose(fin)

    def tache(gen): return kit.maintenant(D, gen)

    def poses(a, suite):
        """enchaîne des images fixes [(pose, images), …] (mouvement lent décomposé, ex. se relever difficilement)"""
        for nom, n in suite:
            a.pose(nom)
            yield n

    def ambiance():                                   # ton de la pièce (vrai enregistrement, 30 s) relancé en continu
        k = 0
        while True:
            son('ambiance/interieur/piece_calme_appartement_01', 0.42, dur=30.0, fi=1.5 if k else 0.0, fo=1.5)
            if k % 2 == 0: son('tech/machines/ventilateur_ordinateur_01', 0.10, at=Ch, dur=9.9, fi=0.8, fo=0.8)
            k += 1
            yield 28 * 30

    def pulse_alarme():                               # lumière d'alarme : pulsation rouge BRÈVE (fin de scène)
        va = decor2.variante('reunion', 'int_alarme'); amp = 0.0; k = 0
        while True:
            amp += (etat['alarme'] - amp) * 0.12
            if amp > 0.01:
                b = dict(D.bg); b['mix'] = (va, max(0.0, amp * (0.42 + 0.36 * math.sin(k * 2 * math.pi / 24.0)))); D.bg = b
            elif D.bg.get('mix'):
                b = dict(D.bg); b.pop('mix', None); D.bg = b
            k += 1
            yield 1

    def voyant(couleur, amt):
        It.core = dict(It.core or {}, color=couleur, amt=amt)

    hc_ch = kit.hauteur_debout(Ch)
    ecr = D.fx('r_s05_ecran', 100000, 'over', x=Ch.x - 46.0, y=hc_ch * 0.85, w=26.0, h=16.0, couleur='cyan', defile=1.0)
    ecr['keep'] = True

    def main():
        D.go(ambiance(), 'real'); D.go(pulse_alarme(), 'fx')
        # ============================================================ #0 : la salle calme, puis la réapparition brutale
        kit.plan_large(D, -320.0, z=3.7, pieds=0.76, duree=50, label='la salle de réunion, fin d\'après-midi')
        son('tech/clavier/clavier_rapide_03', 0.32, at=Ch, dur=1.5, fo=0.4)
        yield 44
        kit.plan_large(D, -110.0, z=4.4, pieds=0.74, duree=150, pousse=1.04, label='réapparition : Chaos Control')
        fl = D.flash(12, alpha=0.95); fl['keep'] = True
        D.fx('r_teleport', 16, 'over', x=E.x, y=0.0, h=40.0, couleur='blanc', sens=-1, force=1.0)
        son('puissance/teleportation/apparition_claque_01', 0.9, at=E); son('puissance/teleportation/teleport_whoosh_01', 0.6, at=E)
        decor2.choc(D, E.x, 0.0, force=0.35)
        decor2.lumiere(D, E.x, 20.0, '#ffffff', 1.0, 160.0, 14)
        E.visible = A.visible = True
        E.play('court', fps=24, loop='loop'); E.trail_n = 3; E.trail_alpha = 0.35
        A.pose('r37_1', air=True); A.y = 9.0
        L.pose('sursaut'); K.pose('hesite_main_levee'); Ch.face = 1; Ch.play('surprise_saute', loop='once')
        lache = None; vy = 0.0
        for i in range(34):                             # Evan court encore ; Ashura lui échappe et s'écrase au sol
            if i < 22: E.x += 12.0 if i < 12 else 12.0 - (i - 12) * 1.1
            if i == 12:
                E.play('derape', fps=14, loop='once'); E.trail_n = 0
                son('combat/chutes/glissade_legere_01', 0.7, at=E)
            if lache is None and i == 4:
                lache = i; vy = 1.6; A.play(['r40_0', 'r40_1', 'r40_2'], fps=12, loop='once', air=False)
            if lache is not None and A.y > 0:
                A.x += 5.0; A.y = max(0.0, A.y + vy); vy -= 0.8
                if A.y <= 0.0:
                    A.play(['r40_2', 'r40_3', 'r40_4', 'r40_5'], fps=10, loop='once', air=False)
                    son('combat/chutes/chute_corps_carrelage_02', 0.8, at=A); D.cam.shake(3, 6)
            elif lache is None:
                A.x = E.x + 9.0
            yield 1
        A.pose('a_terre_sur_le_dos')
        E.face = -1; E.play(['r54_0', 'r54_1', 'r54_2', 'r54_3', 'r54_4', 'r54_5', 'r54_6'], fps=6, loop='once')
        son('combat/chutes/chute_legere_01', 0.5, at=E)
        yield 34
        E.play(['r5_5', 'r5_6', 'r5_7', 'r5_8'], fps=8, loop='once')    # il s'assoit, adossé, essoufflé
        son('combat/whoosh/whoosh_vetement_02', 0.35, at=E)
        yield 18
        E.pose('assis_sol')
        yield 16
        # ============================================================ #1–2 : Luna (pas encore inquiète), Ink
        L.face = K.face = 1; Ch.pose('surprise')
        gp(L, duree=110)
        yield 6
        yield from F.L(1, pose='main_levee_blasee')
        gp(K, duree=80)
        yield 4
        yield from F.L(2, pose='hesite_main_levee', apres='hesite_main_levee')
        # ============================================================ #3–5 : Luna se précipite vers lui
        kit.plan_large(D, -220.0, z=5.6, pieds=0.74, duree=60, label='Luna se précipite vers Ashura')
        L.play('court', fps=14, loop='loop'); son('ambiance/pas/pas_rapides_beton_01', 0.4, at=L, dur=0.9, fo=0.3)
        yield from D.move(L, x=-176.0, dur=20, e='out')
        L.d = 24.0; L.pose('main_a_la_bouche')
        yield 10
        A.pose('a_terre_sur_le_dos')
        kit.plan_a_deux(D, L, A, duree=120, label='Luna et Ashura au sol')
        yield 8
        yield from F.L(4, pose='main_a_la_bouche')
        gp(A, taille=0.75, duree=110)                    # toujours allongé sur le dos : il minimise
        yield 8
        yield from F.L(5, apres='a_terre_sur_le_dos')
        yield 8
        # ============================================================ #6–7 : Evan, Chann
        gp(E, duree=150)
        yield 10
        yield from F.L(6)
        gp(Ch, taille=0.8, duree=60)
        yield 4
        yield from F.L(7, pose='surprise', apres='surprise')
        # ============================================================ #8–9 : Ashura se relève difficilement ; « Chronox. »
        kit.plan_a_deux(D, L, A, duree=110, label='Ashura se relève difficilement')
        yield 8
        son('combat/pas/pieds_traines_01', 0.35, at=A); son('combat/whoosh/whoosh_vetement_03', 0.3, at=A)
        yield from poses(A, [('a_terre_sur_le_dos', 8), ('r41_0', 16), ('douleur_forte', 22), ('blesse_debout', 18)])
        L.pose('neutre_bras_croises'); L.face = 1
        A.face = -1
        yield 12
        D.mark('musA0')
        gp(A, duree=130)
        yield 8
        yield from F.L(9, pose='blesse_debout', apres='regard_baisse')
        yield 24
        # ============================================================ #10–12 : Ink cesse de sourire ; champ / contrechamp
        K.pose('regard_camera')
        gp(K, duree=50)
        yield 16
        K.pose('neutre')
        D.cam.to(10, 'out', zmul=1.08)
        yield 28
        kit.champ(D, K, A, duree=110, label='champ : Ink')
        yield 4
        yield from F.L(11, pose='neutre')
        kit.contrechamp(D, A, K, duree=110, label='contrechamp : Ashura')
        yield 4
        yield from F.L(12, pose='yeux_fermes_tete_basse', apres='regard_baisse')
        yield 22
        # ============================================================ #13 : Chann cherche le serveur Undertale (interface)
        Ch.face = -1; Ch.pose('main_tendue')
        kit.plan_large(D, -440.0, z=5.6, pieds=0.74, duree=60, label='Chann à son poste')
        son('tech/clavier/clavier_rapide_01', 0.4, at=Ch, dur=2.0, fo=0.3)
        D.fx_set(ecr, defile=3.0)
        yield 34
        kit.plan_large(D, E.x - 30.0, z=6.0, pieds=0.74, duree=50, label='Evan se relève')       # il se relève pour regarder l'écran
        E.play(['r5_8', 'r5_7', 'r5_6', 'r5_5', 'r5_4'], fps=8, loop='once')
        son('combat/whoosh/whoosh_vetement_01', 0.3, at=E)
        yield 22
        E.pose('neutre_profil')
        yield 14
        kit.plan_large(D, -470.0, z=6.2, duree=170, pousse=1.05, label='la recherche')
        n13 = 132
        D.ui('s05_recherche', n13)
        for j in range(4): son('tech/clavier/bouton_interface_0%d' % (j % 3 + 1), 0.4, f=D.f + RECH['tape'] + 6 * j)
        son('tech/clavier/clic_bouton_01', 0.5, f=D.f + RECH['fin_tape'])
        son('tech/bips/acces_refuse_buzzer_01', 0.45, f=D.f + RECH['resultat'])
        son('tech/bips/erreur_buzz_jeu_02', 0.35, f=D.f + RECH['liens'] + 8)
        yield RECH['resultat']
        D.fx_set(ecr, couleur='rouge', defile=0.4)
        yield n13 - RECH['resultat'] - 4
        # ============================================================ #14–16 : « Le serveur existe plus. » ; Evan fixe l'écran
        Ch.face = 1
        gp(Ch, taille=0.8, duree=110)
        yield 6
        yield from F.L(14, pose='triste', apres='triste')
        E.face = -1; E.pose('portrait_serieux')
        gp(E, duree=60 + F.duree(16) + 40, pousse=1.06, label="Evan fixe l'écran")
        yield 54
        yield from F.L(16, pause=20)
        E.pose('tete_baissee')
        kit.plan_groupe(D, K, L, A, E, duree=70, label='silence')
        yield 46
        D.mark('musA1')
        # ============================================================ #17–23 : Erzo entre sans frapper, et repart
        kit.plan_large(D, 290.0, z=5.0, pieds=0.74, duree=200, label='Erzo entre sans frapper')
        E.pose('neutre_profil'); A.pose('blesse_debout')
        son('ambiance/portes/porte_ouverture_01', 0.55, at=600.0)
        yield 16
        son('ambiance/pas/pas_chaussures_parquet_01', 0.32, at=R, dur=3.2, fo=0.5)
        yield from marche(R, 250.0, vit=3.0, fps=12, fin='neutre_3_4_calme')
        R.face = -1
        yield 10
        gp(R, duree=70)
        yield 4
        yield from F.L(18)
        L.face = 1
        gp(L, duree=60)
        yield 2
        yield from F.L(19, pose='blasee_yeux_mi_clos', apres='neutre_bras_croises')
        gp(R, duree=60)
        yield 10
        yield from F.L(20, pose='blase_yeux_mi_clos', apres='blase_yeux_mi_clos', pause=26)
        kit.plan_large(D, 270.0, z=5.4, pieds=0.74, duree=90, label='il commence à repartir')
        R.play('s_eloigne_blase', fps=6, loop='once')
        yield 16
        R.face = 1
        son('ambiance/pas/pas_chaussures_parquet_01', 0.25, at=R, dur=1.2, fo=0.3)
        tache(marche(R, 300.0, vit=2.4, fps=11))
        yield 12
        E.face = 1; E.pose('portrait_bras_croises')
        gp(E, duree=80)
        yield 2
        yield from F.L(22)
        R.pose('neutre_3_4_calme'); R.face = 1
        kit.plan_large(D, 270.0, z=5.4, pieds=0.74, duree=60, label='Erzo s\'arrête')
        yield 14
        R.face = -1
        yield 12
        gp(R, duree=110)
        yield 4
        yield from F.L(23, pose='gene_se_gratte_la_tete', apres='blase_yeux_mi_clos')
        yield 18
        # ============================================================ #24–28 : Darky, Sasaki, puis Hanane
        E.pose('neutre_profil'); E.face = 1
        kit.plan_large(D, 340.0, z=4.6, pieds=0.74, duree=190, label='Darky et Sasaki arrivent, suivis d\'Hanane')
        R.pose('neutre_3_4_calme')
        son('ambiance/pas/pas_homme_parquet_01', 0.3, at=Dk, dur=3.4, fo=0.5)
        tache(marche(Dk, 392.0, anim='marche_mains_jointes', vit=2.0, fps=8, fin='neutre'))
        yield 14
        tache(marche(T, 345.0, vit=2.3, fps=11, fin='neutre_profil'))
        yield 34
        son('ambiance/pas/pas_talons_01', 0.22, at=H, dur=2.0, fo=0.4)
        tache(marche(H, 450.0, vit=2.6, fps=12, fin='neutre_poings_sur_hanches'))
        yield 58
        for a in (Dk, T, H): a.face = -1
        E.pose('neutre_profil'); E.face = 1
        kit.plan_groupe(D, R, T, Dk, H, duree=70, label='les nouveaux venus')
        yield 12
        gp(Dk, duree=90)
        yield 2
        yield from F.L(25, pose='bras_ouverts_exaspere')
        gp(T, duree=60)
        yield 2
        yield from F.L(26, pose='pointe_du_doigt_surpris')
        gp(A, duree=40, label='Ashura, dans un sale état')
        A.face = 1; A.pose('regard_baisse')
        yield 30
        gp(H, duree=90)
        yield 4
        yield from F.L(27, pose='regard_en_coin', apres='regard_en_coin')
        E.pose('haussement_epaules')
        gp(E, taille=0.8, duree=90)
        yield 2
        yield from F.L(28, pose='haussement_epaules', apres='haussement_epaules', pause=26)
        # ============================================================ #29 : bruit métallique dehors ; le voyant d'Itsu
        D.mark('musB0')
        kit.plan_large(D, -70.0, z=4.4, pieds=0.72, duree=60, label='un bruit métallique dehors')
        son('tech/pas_robot/robot_ecrase_sol_01', 0.85, at=-200.0); son('combat/metal/metal_tres_lourd_01', 0.7, at=-200.0)
        son('puissance/grondements/tremblement_01', 0.6, dur=2.5, fo=1.0)
        D.cam.shake(5, 14); decor2.choc(D, 0.0, 0.0, force=0.5, rayon=1600.0)
        yield 7
        for a, p in ((E, 'de_dos'), (A, 'dos_tourne'), (L, 'de_dos'), (K, 'de_dos')):       # tous se tournent vers les baies
            a.pose(p)
        son('combat/whoosh/whoosh_vetement_01', 0.3, at=E)
        Ch.pose('surprise')
        yield 30
        kit.plan_large(D, 360.0, z=4.6, pieds=0.72, duree=50, label='les autres se retournent aussi')
        R.pose('de_dos'); T.pose('de_dos_debout')
        yield 6
        Dk.pose('de_dos')
        yield 4
        H.pose('de_dos')
        yield 22
        It.d = 0.0; It.pose('eteint_de_face')
        gp(It, taille=0.95, duree=80, label='Itsu : le voyant')
        yield 18
        son('tech/bips/bip_appareil_02', 0.6, at=It)
        voyant('#ffffff', 1.15)
        decor2.lumiere(D, It.x, 22.0, '#ffffff', 0.5, 40.0, 30)
        yield 30
        voyant('#ff2a1a', 0.7)
        yield 22
        # ============================================================ #30–33 : Chann se retourne ; « Attendez... » ; l'alerte
        Ch.face = -1; Ch.pose('neutre')
        gp(Ch, taille=0.8, duree=110, label='Chann se retourne')
        yield 8
        Ch.play('demi_tour', fps=10, loop='once')
        yield 16
        Ch.face = 1; Ch.pose('doigt_leve')
        yield 6
        yield from F.L(31, pose='doigt_leve', apres='surprise')
        D.mark('alerte')
        etat['alarme'] = 1.0
        D.fx_set(ecr, couleur='rouge', defile=4.0)
        son('tech/alarmes/alarme_incendie_01', 0.5, dur=4.0, fo=1.2)
        son('tech/bips/erreur_buzz_jeu_01', 0.5)
        for a, p in ((E, 'pret_poings'), (A, 'poings_serres'), (L, 'en_garde'), (K, 'pret_au_combat'), (R, 'neutre_garde_profil'),
                     (Dk, 'surprise_main_tendue'), (T, 'choque'), (H, 'genoux_flechis')):
            a.pose(p)
        E.face = 1; A.face = 1; L.face = 1; K.face = 1
        kit.plan_groupe(D, K, L, A, E, duree=60, pousse=1.04, label='alerte')
        F.info('SÉCURITÉ', F.texte(33), style='alerte', pos='centre', dur=104, scale=1.35)
        yield 52
        kit.plan_groupe(D, R, T, Dk, H, duree=60, pousse=1.04, label='alerte : les autres')
        yield 56
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    # ---- musique : deux extraits (révélation -> entrée d'Erzo ; bruit métallique -> fin)
    mk = D.marks
    a0, a1, b0 = mk.get('musA0', 300), mk.get('musA1', 900), mk.get('musB0', 2000)
    b1 = mk.get('fin', D.N - 30) + 30
    wav = musique_en_deux(D, a0, a1 + 60, b0, b1)
    cles = [(0, -11.0), (mk.get('alerte', b1 - 100) - 4, -11.0), (mk.get('alerte', b1 - 100) + 6, -5.0), (D.N, -5.0)]
    kit.musique(D, wav, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.6, cles=cles,
                credit=CREDIT_MUS + ' — deux extraits : %.1f–%.1f s et %.1f–%.1f s du morceau'
                % (MUS_DEBUT, MUS_DEBUT + (a1 + 60 - a0) / 30.0, MUS_DEBUT + (a1 + 60 - a0) / 30.0,
                   MUS_DEBUT + (a1 + 60 - a0 + b1 - b0) / 30.0))
    D.kit['s05'] = {k: v for k, v in mk.items()}
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(130.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s05 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 20) / 30.0)
    print('  [s05] repères (images) :', D.kit['s05'])
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(8, 16))
