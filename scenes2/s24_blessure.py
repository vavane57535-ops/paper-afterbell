"""s24 — « Une blessure qui ne s'est jamais refermée » (battements #0–45) — FPE : Le Dernier Fondateur.
Cour en ruine (ciel d'orage strié de rouge) : Chronox abîmé dont l'aura grandit, ses archives (serveurs supprimés), l'icône
d'Alfa ; la musique s'arrête (#13) ; flashbacks dans `memoire` (vocal Ashura/Alfa, Evan/Alfa, dispute, conversation
interrompue) ; transformations DARK ASHURA puis DARK EVAN sur l'intro de dark_evan_dark_ashura_vs_chronox.mp3 (0 -> 12 s ;
s25 reprend le morceau à 12 s, mêmes positions : Dark Ashura x = -105, Dark Evan x = -190, Chronox x = 150).

  python3 -I scenes2/s24_blessure.py build | png [images…] | (rien = rendu complet -> out/film2/s24.mp4)
"""
import os, sys, math, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, ui, gfx, paths

NOM = 's24'
LUM = 'orage'
MUS_A = 'assets/music/libres/06_tristesse_perte/leap_into_eternity_live_orchestra.mp3'
MUS_B = 'assets/music/libres/07_flashback_nostalgique/going_different_ways.mp3'
MUS_C = 'assets/music/film2/dark_evan_dark_ashura_vs_chronox.mp3'
INTRO_C = 12.0           # s25 reprend MUS_C à 12 s
W, H = ui.W, ui.H


# ================================================================================================ interfaces de la scène
def _txt(dst, s, x, y, size, col, a, font='monts', anchor='l'):
    ui.put_text(dst, s, x, y, font, size, col, 0, alpha=a, anchor=anchor)


def archives_ui(dst, f, p):
    """archives de Chronox (violet) : icônes de serveurs supprimés ; focus -> l'icône d'Alfa grandit ; suppr -> barrée rouge"""
    t = p['t']; dur = p.get('dur') or 99999
    k = min(1.0, (t + 1) / 10.0) * min(1.0, max(0.0, (dur - t) / 8.0)) * p.get('a', 1.0)
    if k <= 0.01: return
    foc = p.get('focus', 0.0); sup = p.get('suppr', 0.0)
    x0, y0, x1, y1 = W * 0.20, H * 0.05, W * 0.80, H * 0.47
    gfx.fill_poly(dst, np.array(ui.rrect(x0 + 8, y0 + 10, x1 + 8, y1 + 10, 22), np.float32), (0, 0, 0), 0.35 * k)
    gfx.fill_poly(dst, np.array(ui.rrect(x0, y0, x1, y1, 22), np.float32), gfx.hexc('#1a1030'), 0.86 * k)
    gfx.fill_poly(dst, np.array(ui.rrect(x0, y0, x1, y0 + 8, 4), np.float32), gfx.hexc('#9b6cff'), k)
    _txt(dst, 'ARCHIVES', x0 + 34, y0 + 26, 34, '#b59cff', k, 'montbold')
    cols = ['#5b8cff', '#23a55a', '#f0b232', '#e05fa8', '#3fb6c9', '#9b6cff', '#c8743c', '#7a8597', '#d24d4d', '#4dbf8a']
    lettres = 'KNVSHAMTRL'
    r = 46
    for i in range(10):
        cx = x0 + (x1 - x0) * (0.12 + 0.19 * (i % 5)); cy = y0 + (y1 - y0) * (0.38 + 0.38 * (i // 5))
        if i == 5:
            continue
        a = k * (1.0 - 0.8 * foc) * (0.55 + 0.45 * min(1.0, max(0.0, (t - 4 * i) / 8.0)))
        if a <= 0.01: continue
        ui.cv2_disc(dst, cx, cy, r, gfx.hexc(cols[i]), 0.55 * a)
        _txt(dst, lettres[i], cx, cy - 26, 50, '#e8e8f0', 0.8 * a, 'montbold', 'c')
        gfx.fill_poly(dst, np.array([(cx - r * 0.8, cy - r * 0.7), (cx - r * 0.6, cy - r * 0.9), (cx + r * 0.8, cy + r * 0.7),
                            (cx + r * 0.6, cy + r * 0.9)], np.float32), gfx.hexc('#f23f43'), 0.85 * a)
    # icône d'Alfa (index 5) : grandit et vient au centre
    u = foc * foc * (3 - 2 * foc)
    cx0 = x0 + (x1 - x0) * 0.12; cy0 = y0 + (y1 - y0) * 0.76
    cx = cx0 + (W / 2 - cx0) * u; cy = cy0 + (y0 + (y1 - y0) * 0.46 - cy0) * u
    rr = r + (118 - r) * u
    d = int(rr * 2)
    if foc > 0.01:
        ui.cv2_disc(dst, cx, cy, rr + 7, gfx.hexc('#9b6cff'), 0.9 * k * min(1.0, foc * 3))
    gfx.over_pm(dst, ui.avatar_pm('alfa', d, '#2b2d31'), int(cx - d / 2), int(cy - d / 2), k)
    if foc > 0.6:
        al = k * min(1.0, (foc - 0.6) / 0.3)
        _txt(dst, 'Propriétaire : Alfa', cx, cy + rr + 16, 44, '#f0f0f5', al, 'montbold', 'c')
    if sup > 0.01:
        ui.cv2_disc(dst, cx, cy, rr, gfx.hexc('#000000'), 0.55 * k * sup)
        q = rr * 0.9
        gfx.fill_poly(dst, np.array([(cx - q, cy - q * 0.8), (cx - q * 0.8, cy - q), (cx + q, cy + q * 0.8), (cx + q * 0.8, cy + q)], np.float32),
                      gfx.hexc('#f23f43'), 0.95 * k * sup)
        gfx.fill_poly(dst, np.array([(cx + q, cy - q * 0.8), (cx + q * 0.8, cy - q), (cx - q, cy + q * 0.8), (cx - q * 0.8, cy + q)], np.float32),
                      gfx.hexc('#f23f43'), 0.95 * k * sup)


def vocal_ui(dst, f, p):
    """souvenir : salon vocal Discord (deux avatars, anneau vert sur celui qui parle), un peu passé (souvenir)"""
    t = p['t']; dur = p.get('dur') or 99999
    k = min(1.0, (t + 1) / 12.0) * min(1.0, max(0.0, (dur - t) / 10.0)) * 0.92
    if k <= 0.01: return
    x0, y0, x1, y1 = W * 0.50, H * 0.22, W * 0.92, H * 0.62
    gfx.fill_poly(dst, np.array(ui.rrect(x0, y0, x1, y1, 22), np.float32), gfx.hexc('#232428'), 0.97 * k)
    _txt(dst, 'SALON VOCAL', x0 + 30, y0 + 22, 32, '#9aa0a8', k, 'montbold')
    _txt(dst, p.get('heure', '02:47'), x1 - 30, y0 + 22, 32, '#9aa0a8', k, 'montbold', 'r')
    qui = p.get('qui', ('ashura', 'alfa')); noms = p.get('noms', ('Ashura', 'Alfa'))
    parle = (int(t) // 34) % 2
    for j in range(2):
        cx = x0 + (x1 - x0) * (0.28 + 0.44 * j); cy = y0 + (y1 - y0) * 0.52
        if j == parle:
            ui.cv2_disc(dst, cx, cy, 98, gfx.hexc('#23a55a'), k)
        ui.cv2_disc(dst, cx, cy, 91, gfx.hexc('#232428'), k)
        gfx.over_pm(dst, ui.avatar_pm(qui[j], 176, '#2b2d31'), int(cx - 88), int(cy - 88), k)
        _txt(dst, noms[j], cx, cy + 108, 40, '#f0f0f5', k, 'montbold', 'c')


def messages_ui(dst, f, p):
    """souvenir : fil de messages (texte flouté : barres) ; dispute = barres rouges ; tape = « … » qui s'arrête net"""
    t = p['t']; dur = p.get('dur') or 99999
    k = min(1.0, (t + 1) / 8.0) * min(1.0, max(0.0, (dur - t) / 10.0)) * 0.92
    if k <= 0.01: return
    x0, y0, x1, y1 = W * 0.50, H * 0.22, W * 0.92, H * 0.62
    gfx.fill_poly(dst, np.array(ui.rrect(x0, y0, x1, y1, 22), np.float32), gfx.hexc('#313338'), 0.97 * k)
    bul = p.get('bulles', [])
    yy = y0 + 30
    for i, (qui, larg, col) in enumerate(bul):
        a = k * min(1.0, max(0.0, (t - 9 * i) / 6.0))
        if a <= 0.01: continue
        gfx.over_pm(dst, ui.avatar_pm(qui, 64, '#313338'), int(x0 + 26), int(yy), a)
        for ln in range(2):
            w = (x1 - x0 - 150) * (larg if ln == 0 else larg * 0.6)
            gfx.fill_poly(dst, np.array(ui.rrect(x0 + 110, yy + 8 + ln * 30, x0 + 110 + w, yy + 28 + ln * 30, 9), np.float32), gfx.hexc(col), 0.8 * a)
        yy += 86
    if p.get('tape'):
        tt = p.get('tape_stop', 99999)
        a = k * (1.0 if t < tt else max(0.0, 1.0 - (t - tt) / 20.0))
        if a > 0.01:
            gfx.over_pm(dst, ui.avatar_pm(p['tape'], 64, '#313338'), int(x0 + 26), int(yy), a)
            for j in range(3):
                ph = 0.5 + 0.5 * math.sin(min(t, tt) * 0.3 - j * 0.9)
                ui.cv2_disc(dst, x0 + 130 + j * 34, yy + 32, 10, gfx.hexc('#b5bac1'), a * (0.35 + 0.65 * ph))


ui.UI['s24_archives'] = archives_ui
ui.UI['s24_vocal'] = vocal_ui
ui.UI['s24_messages'] = messages_ui


# ================================================================================================ musique (une seule piste)
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_composee(D):
    m = D.marks
    f13, ffb, fre, ftr, N = m['m13'], m['m_flash'], m['m_retour'], m['m_trans'], D.N
    nom = 's24_musique_%d_%d_%d_%d_%d.wav' % (f13, ffb, fre, ftr, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's24_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's24_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        A, B, C = _decode(MUS_A), _decode(MUS_B), _decode(MUS_C)
        out = np.zeros((int((N + 90) / 30.0 * SR), 2), np.float32)

        def pose(src, s0, t0, dur, db, fi, fo):
            i0 = int(s0 * SR); n = int(dur * SR); j0 = int(t0 * SR)
            seg = src[i0:i0 + n].copy(); n = len(seg)
            if n <= 0: return
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi > 0: g[:int(fi * SR)] *= np.linspace(0, 1, len(g[:int(fi * SR)]), dtype=np.float32)
            if fo > 0:
                kk = min(n, int(fo * SR)); g[n - kk:] *= np.linspace(1, 0, kk, dtype=np.float32)
            n = min(n, len(out) - j0)
            out[j0:j0 + n] += seg[:n] * g[:n, None]
        pose(A, 0.0, 0.0, f13 / 30.0 + 0.4, -4.0, 1.5, 0.5)                          # s'arrête au #13
        pose(B, 0.0, (ffb - 10) / 30.0, (ftr + 20 - ffb) / 30.0, -2.0, 1.2, 1.5)      # flashbacks
        pose(C, 0.0, ftr / 30.0, (N - ftr) / 30.0 + 0.2, 0.0, 0.3, 0.0)             # intro des transformations (0 -> 12 s)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.0, cles=[],
                credit="« Leap Into Eternity » par Matthew Pablo (www.matthewpablo.com) — CC-BY 3.0, OpenGameArt ; "
                       "« Going Different Ways » by Eric Matyas www.soundimage.org ; "
                       "musique fournie par l'utilisateur : " + MUS_C + ' (0 à 12 s, s25 reprend à 12 s)')
    print('  [s24] musique : arrêt image %d ; flashbacks %d-%d ; transformations image %d -> fin %d (%.2f s du morceau)'
          % (f13, ffb, fre, ftr, N, (N - ftr) / 30.0))


# ================================================================================================ la scène
def build(duree=150.0, final=False):
    D, S = kit.scene(duree, vue='r2:cour:ruine', lumiere=LUM)
    F = film2.Film(D, 24)
    D.bg['mix'] = (decor2.variante('cour', 'rouge', 'ruine'), 0.30)          # glitchs rouges, mais lisible
    # souvenirs : acteurs à part (noms distincts)
    AM = S.add('ashura', x=-9000, face=1, name='ashura_souvenir', visible=False); AM.pose('explique_main_tendue')
    EM = S.add('evan2', x=-9000, face=1, name='evan_souvenir', visible=False); EM.pose('neutre_profil')
    AL = S.add('alfa', x=-9000, face=-1, name='alfa_souvenir', visible=False); AL.pose('explique_main_tendue')
    # formes sombres (cachées jusqu'à leur transformation)
    DA = kit.acteur(D, 'darkashura', -9000, 1, 0, 'poing_serre'); DA.visible = False
    DE = kit.acteur(D, 'darkevan', -9000, 1, 0, 'poings_serres'); DE.visible = False
    CH = F.acteur('Chronox', 150, face=-1, pose='garde'); CH.visible = False
    A = F.acteur('Ashura', -105, face=1, pose='neutre')
    E = F.acteur('Evan', -190, face=1, pose='neutre_profil')
    L = F.acteur('Luna', -262, face=1, d=8, pose='neutre_bras_croises')
    I = F.acteur('Ink', -318, face=1, d=-6, pose='neutre')
    R = F.acteur('Erzo', -370, face=1, d=10, pose='neutre_garde_profil')
    Hn = F.acteur('Hanane', -420, face=1, d=2, pose='neutre_poings_sur_hanches')
    for k in range(9):
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.28, f=k * 660, dur=25.0, fi=2.0, fo=2.0)
    st = dict(aura=0.25)
    aur = {}

    def aura_on(a, coul, it, k=1.6, cle=None):
        h = a.sh.stand_h * k
        aur[cle or a] = [D.fx('r_aura', 99999, 'under', attach=a, h=h, l=h * 0.4, couleur=coul, sombre=True, intensite=it, eclairs=1),
                         D.fx('r_aura', 99999, 'over', attach=a, h=h, l=h * 0.4, couleur=coul, sombre=True, devant=1.0,
                              intensite=it * 0.6, etincelles=0)]

    def aura_set(cle, it):
        for e, q in zip(aur.get(cle, []), (1.0, 0.6)): D.fx_set(e, intensite=it * q)

    def aura_off(cle, fondu=10):
        for e in aur.pop(cle, []): D.stop_fx(e, fondu)

    def rampe(cle, a0, a1, n):
        for i in range(int(n)):
            aura_set(cle, a0 + (a1 - a0) * (i + 1) / n); yield 1

    def tremble(a, n, amp=0.7):
        x0 = a.x
        for i in range(int(n)):
            a.x = x0 + (amp if i % 2 else -amp); yield 1
        a.x = x0

    def tween(dct, cle, v0, v1, n):
        for i in range(int(n)):
            u = (i + 1) / n; dct[cle] = v0 + (v1 - v0) * u * u * (3 - 2 * u); yield 1

    def regards():
        for a in (A, E, L, I, R, Hn): a.look(CH)
        CH.look(E)

    def main():
        regards()
        # ================================================================ #0 : Chronox réapparaît dans les débris
        kit.plan_large(D, 0.0, z=4.0, pieds=0.82)
        yield 30
        CH.visible = True; CH.play('apparait', loop='once')
        D.fx('r_teleport', 16, 'over', x=CH.x, y=0.0, h=CH.sh.stand_h, couleur='violet', sens=-1)
        D.fx('r_poussiere', 26, 'over', x=CH.x, y=0.0, force=0.7)
        kit.sfx(D, 'puissance/teleportation/apparition_claque_01', 0.8, at=CH)
        D.cam.shake(3, 12)
        aura_on(CH, 'sombre', 0.25, 1.3, cle='ch')
        yield 22
        CH.pose('garde')
        kit.gros_plan(D, CH, taille=1.0)
        kit.sfx(D, 'puissance/charge/aura_03', 0.5, at=CH, dur=4.0, fo=1.0)
        yield from rampe('ch', 0.25, 0.7, 60)
        CH.pose('neutre')
        kit.plan_a_deux(D, E, CH)
        yield 24
        # ================================================================ #1–7
        kit.champ(D, CH, E)
        yield from F.L(1, pose='main_hanche')
        yield from F.L(2, cadre='gros', pose='pret_poings')
        yield from F.L(3, cadre='gros', pose='tend_la_main')
        yield from F.L(4, cadre='gros', pose='bras_croises')
        kit.champ(D, CH, E)
        yield from F.L(5, pose='regarde_de_haut')
        kit.gros_plan(D, E); E.pose('neutre_profil')                          # #6 Evan ne répond pas
        yield 54
        kit.champ(D, CH, A)
        yield from F.L(7, pose='reflexion')
        # ================================================================ #8 : archives, icônes de serveurs supprimés
        CH.pose('presentation')
        kit.sfx(D, 'tech/bips/bip_appareil_01', 0.6)
        arch = D.ui('s24_archives', None, focus=0.0, suppr=0.0)
        kit.plan_a_deux(D, A, CH)
        yield 70
        yield from F.L(9, cadre='gros', pose='presentation')
        # ================================================================ #10–12 : Ashura remarque une icône ; Alfa
        kit.gros_plan(D, A); A.pose('surprise')
        yield 36
        yield from F.L(11, pose='surprise')
        kit.sfx(D, 'tech/bips/bip_appareil_02', 0.6)
        kit.maintenant(D, tween(arch['p'], 'focus', 0.0, 1.0, 40))
        kit.gros_plan(D, CH, taille=1.0)
        yield 70
        # ================================================================ #13 : la musique s'arrête
        D.mark('m13')
        kit.sfx(D, 'ambiance/coeur/battement_coeur_lent_01', 0.6, dur=6.0, fi=0.5, fo=1.0)
        kit.gros_plan(D, A, taille=1.2); A.pose('regard_baisse')
        yield 50
        yield from F.L(14, pose='regard_baisse')
        yield from F.L(15, cadre='gros', pose='regarde_de_haut')
        yield from F.L(16, cadre='gros', pose='colere_explose', pos='cri')
        yield from F.L(17, cadre='gros', pose='ricane_main_visage')
        kit.gros_plan(D, E); E.pose('surprise')                               # #18 Evan fixe l'écran
        yield 40
        yield from F.L(19, pose='choque_face')
        yield from F.L(20, cadre='gros', pose='neutre')
        # ================================================================ #21–23 : défilement, SERVEUR SUPPRIMÉ
        CH.pose('presentation')
        kit.plan_a_deux(D, A, CH)
        kit.sfx(D, 'tech/bips/erreur_buzz_jeu_01', 0.6)
        kit.maintenant(D, tween(arch['p'], 'suppr', 0.0, 1.0, 20))
        yield 26
        F.info('', F.texte(22), style='alerte', pos='bas', dur=160)
        yield 40
        yield F.carte(23, style='alerte', pos='bas', slot=1, dur=120)
        arch['dur'] = D.f - arch['t0'] + 10
        # ================================================================ #24 : long silence
        kit.plan_groupe(D, A, E, CH)
        A.pose('regard_baisse'); E.pose('abattu'); L.pose('main_a_la_bouche')
        kit.sfx(D, 'ambiance/coeur/battement_coeur_lent_01', 0.5, dur=4.0, fi=0.3, fo=1.0)
        yield 90
        yield from F.L(25, cadre='gros', pose='poings_serres')
        yield from F.L(26, cadre='gros', pose='bras_croises')
        kit.gros_plan(D, A, taille=1.2); A.pose('poings_serres')             # #27 Ashura tremble
        kit.maintenant(D, tremble(A, 300))
        yield 40
        yield from F.L(28, pos='cri')
        kit.gros_plan(D, CH, taille=1.2); CH.pose('regarde_de_haut')          # #29
        yield 36
        yield from F.L(30)
        yield 20
        # ================================================================ #31–35 : flashbacks
        D.mark('m_flash')
        D.flash(7, alpha=0.9)
        vis = [a for a in D.actors if a.visible]
        for a in vis: a.visible = False
        aura_set('ch', 0.0)
        decor2.pose(D, 'memoire', lumiere='espace')
        AM.warp(-26.0, 0.0); AL.warp(26.0, 0.0); AM.face = 1; AL.face = -1
        AM.visible = True                                    # Alfa : jamais de sprite, seulement son avatar (vocal, messages)
        AM.pose('explique_main_tendue')
        voc = D.ui('s24_vocal', 170, qui=('ashura', 'alfa'), noms=('Ashura', 'Alfa'), heure='02:47')
        kit.plan_a_deux(D, AM, AL)
        for i in range(5):                                   # #32 : rires, discussions tardives
            yield 34
            AM.pose('neutre_tete_haute' if i % 2 == 0 else 'explique_main_tendue')
        # #33 : Evan et Alfa
        D.flash(5, alpha=0.6)
        AM.visible = False
        EM.warp(-26.0, 0.0); EM.face = 1; EM.visible = True; EM.pose('rire')
        D.ui('s24_vocal', 120, qui=('evan2', 'alfa'), noms=('Evan', 'Alfa'), heure='21:15')
        kit.plan_a_deux(D, EM, AL)
        yield 60
        EM.pose('pouce_leve')
        yield 60
        # messages de dispute
        kit.sfx(D, 'tech/bips/bip_touche_talkie_01', 0.4)
        D.ui('s24_messages', 90, bulles=[('evan2', 0.9, '#c9504c'), ('alfa', 0.8, '#c9504c'), ('evan2', 0.7, '#c9504c')])
        EM.pose('bras_croises')
        yield 54
        EM.face = -1; EM.pose('bras_croises')               # il tourne le dos à la conversation
        kit.plan_a_deux(D, EM, AL)
        yield 50
        # #34 : conversation interrompue
        EM.face = 1; EM.pose('tete_baissee')
        D.ui('s24_messages', 130, bulles=[('evan2', 0.55, '#6d7480')], tape='alfa', tape_stop=48)
        kit.plan_a_deux(D, EM, AL)
        yield 80
        kit.gros_plan(D, EM, taille=0.8)
        yield from F.L(35, acteur=EM, pose='tete_baissee')   # #35 « Non... » à voix basse
        yield 12
        # ================================================================ #36 : retour à la réalité
        D.mark('m_retour')
        D.flash(7, alpha=0.9)
        EM.visible = False
        decor2.pose(D, 'cour', lumiere=LUM, etat='ruine')
        D.bg['mix'] = (decor2.variante('cour', 'rouge', 'ruine'), 0.30)
        for a in vis: a.visible = True
        aura_set('ch', 0.75)
        regards()
        E.pose('abattu'); L.pose('mains_devant_visage')
        kit.plan_groupe(D, A, E, CH)
        yield 40
        # ================================================================ #37–45 : transformations (intro du morceau, 12 s)
        kit.gros_plan(D, A, taille=1.15); A.pose('poings_serres')
        aura_on(A, 'chaos', 0.0, 1.6, cle='a')
        kit.sfx(D, 'puissance/charge/montee_puissance_03', 0.7, at=A)
        kit.maintenant(D, rampe('a', 0.0, 0.9, 50)); kit.maintenant(D, tremble(A, 50, 0.9))
        yield 50
        yield from F.L(38, cadre='gros', pose='mains_devant_visage')
        D.mark('m_trans')                                   # le morceau des formes sombres démarre (0 -> 12 s)
        mt = D.f
        # #39 : explosion sombre -> DARK ASHURA
        kit.gros_plan(D, A, taille=1.0)
        D.flash(6, alpha=0.9)
        aura_off('a', 4)
        A.visible = False; DA.warp(A.x, 0.0); DA.face = 1; DA.visible = True
        DA.play('transformation_sombre', fps=12, loop='once')
        D.fx('r_explosion', 34, 'over', x=DA.x, y=DA.mid, r=40.0, force=0.9, couleur='chaos', fumee=False)
        D.fx('r_onde', 18, 'over', x=DA.x, y=0.0, r=90.0)
        kit.sfx(D, 'puissance/explosions/explosion_moyenne_03', 0.8, at=DA)
        D.cam.shake(6, 20)
        decor2.lumiere(D, DA.x, 30, '#ff3040', 1.2, 300.0, 40)
        aura_on(DA, 'chaos', 0.9, 1.6, cle='da')
        yield 54
        DA.pose('poing_serre'); DA.look(CH)
        D.ui('big_text', 40, text=F.texte(40).rstrip('.'), y=kit.H * 0.16, size=124, fill='#ff3c46', stroke=9)
        yield 40
        # #41 : Evan baisse la tête -> DARK EVAN
        kit.gros_plan(D, E, taille=1.15); E.pose('tete_baissee')
        aura_on(E, 'violet', 0.0, 1.5, cle='e')
        kit.sfx(D, 'puissance/charge/montee_puissance_05', 0.6, at=E)
        kit.maintenant(D, rampe('e', 0.0, 0.8, 34))
        yield 34
        aura_off('e', 4)
        E.visible = False; DE.warp(E.x, 0.0); DE.face = 1; DE.visible = True
        DE.play('transformation_explosion_aura', fps=10, loop='once')
        kit.sfx(D, 'puissance/charge/aura_05', 0.7, at=DE, dur=2.0, fo=0.5)
        yield 26
        D.flash(5, alpha=0.7)
        D.fx('r_explosion', 30, 'over', x=DE.x, y=DE.mid, r=34.0, force=0.8, couleur='violet', fumee=False)
        kit.sfx(D, 'puissance/explosions/explosion_moyenne_05', 0.7, at=DE)
        D.cam.shake(5, 16)
        decor2.lumiere(D, DE.x, 30, '#9b6cff', 1.1, 280.0, 36)
        aura_on(DE, 'violet', 0.9, 1.6, cle='de')
        yield 22
        DE.pose('poings_serres'); DE.look(CH)
        D.ui('big_text', 40, text=F.texte(42).rstrip('.'), y=kit.H * 0.16, size=124, fill='#b48cff', stroke=9)
        yield 40
        # #43–45 : Chronox sourit
        kit.gros_plan(D, CH, taille=1.1)
        yield from F.L(43, pose='regarde_de_haut', pause=6)
        CH.pose('ricane_main_visage')                                         # #44
        yield 20
        yield from F.L(45, pose='ricane_main_visage', apres='bras_croises', pause=6)
        kit.plan_groupe(D, DE, DA, CH)
        reste = mt + int(INTRO_C * 30) - D.f
        if reste < 6:
            kit.avertir(D, f's24 : les transformations dépassent l\'intro du morceau de {(6 - reste) / 30:.1f} s')
        yield max(6, reste)
        D.mark('fin'); F.fin()
        yield D.N

    D.run(main())
    if final: musique_composee(D)
    return D


def build_juste():
    D = build(150.0)
    fin = D.marks.get('fin')
    if fin is None:
        kit.avertir(D, 's24 : la scène dépasse la durée prévue')
        return D
    print('   ------ seconde passe ------')
    D = build(fin / 30.0, final=True)
    print('  repères :', {k: v for k, v in D.marks.items()})
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(8, 0))
