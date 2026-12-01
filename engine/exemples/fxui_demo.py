"""Mini-rendus de contrôle des EFFETS et de l'INTERFACE de la scène d'essai (réutilisables pour tout le film).

  python3 -I engine/exemples/fxui_demo.py [section ...]      -> out/fxui/*.png (+ out/fxui/voix_*.wav pour la section voix)

Sections : echelles, lumiere, scanner, discord, split, effets, soustitres, voix (toutes par défaut).
Chaque section construit une petite scène (Director + Stage), puis rend quelques images (planches et PNG pleine taille).
"""
import os, sys, time, pickle
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import numpy as np, cv2
from engine.director import Director
from engine.moves import Stage
from engine import paths, rtool, render, sprites, audio

OUT = os.path.join(paths.OUT, 'fxui')
os.makedirs(OUT, exist_ok=True)


def sheet(D, idx, name, cols=4, tw=640, th=360):
    p = os.path.join(OUT, name)
    rtool.sheet(D.frames, idx, p, cols=cols, tw=tw, th=th)
    print('  ->', os.path.relpath(p, ROOT))
    return p


def png(D, f, name):
    p = os.path.join(OUT, name)
    cv2.imwrite(p, render.render_frame(D.frames[f]))
    print('  ->', os.path.relpath(p, ROOT))
    return p


# ------------------------------------------------------------------ 6. échelles
def echelles():
    D = Director(4); S = Stage(D)
    keys = ['sasaki', 'evan', 'erzo', 'ashura', 'luna', 'ink', 'hanane', 'metallix', 'darky']
    xs = np.linspace(-150, 150, len(keys))
    acts = []
    for k, x in zip(keys, xs):
        a = S.add(k, x=float(x), face=1); S.idle(a); acts.append(a)

    def main():
        D.bg = dict(kind='world', variant='gold')
        D.cam.cut(cx=0, cy=D.cam.cyg(3.0) + 2, z=3.0)
        S.sub('evan', 'Échelles : x3 (Sasaki, Evan, Erzo, Ashura) et x2 (Luna, Ink, Hanane, Metallix, Darky)', dur=4)
        yield 4
    D.run(main())
    png(D, 2, 'A_echelles_z3.png')
    # garde-fou : Ink forcé à l'échelle 1 (même famille que Metallix à 2/3) -> avertissement attendu
    sprites.SCALE['ink'] = 1.0; sprites.reload('ink')
    D2 = Director(5); S2 = Stage(D2)
    m = S2.add('metallix', x=-20, face=1); i = S2.add('ink', x=20, face=-1); S2.idle(m); S2.idle(i)
    def main2():
        D2.cam.cut(cx=0, cy=D2.cam.cyg(4), z=4); yield 5
    print('  (test du garde-fou : Ink forcé à x1 à côté de Metallix x2/3)')
    D2.run(main2())
    sprites.SCALE.pop('ink'); sprites.reload('ink')


# ------------------------------------------------------------------ 3. contour lumineux + noyau + yeux
def lumiere():
    N = 70
    D = Director(N); S = Stage(D)
    M = S.add('metallix', x=0, face=-1)
    S.idle(M)

    def main():
        D.bg = dict(kind='world', variant='gold')
        cam = D.cam
        cam.cut(cx=0, cy=cam.cyg(9.0) + 4, z=9.0)
        yield 8                                         # 0-7 : sans contour lumineux
        S.rim(M, '#cfe6ff', amt=0.9, light=(1.0, 0.7), halo=0.45)
        yield 8                                         # 8-15 : contour lumineux bleu-blanc (lumière du ciel derrière lui)
        S.core_pulse(M, n=1, period=22, peak=1.0, base=0.15)
        yield 24                                        # 16-39 : le noyau pulse une fois
        # très gros plan sur le torse : le noyau s'allume en grand, puis les yeux
        M.pose('vol', air=False); M.y = 0
        cam.cut(cx=M.x + 2, cy=M.y + 26, z=26.0)
        S.core(M, amt=1.0, dur=8)
        yield 10
        S.eyes(M, amt=1.0, dur=6, streak=0.6)
        yield N
    D.run(main())
    sheet(D, [2, 10, 18, 22, 30, 42, 50, 62], 'B_contour_noyau_yeux.jpg', cols=4)
    png(D, 21, 'B_noyau_pic.png')
    png(D, 62, 'B_tgp_noyau_yeux.png')
    # planche de contrôle : point du noyau et tuyères estimés image par image
    sh = sprites.sheet('metallix')
    ids = ['r2_10', 'r2_1', 'r2_7', 'r3_21', 'r0_10', 'r0_11', 'r7_18', 'r11_0', 'r4_6', 'r1_6', 'r7_10', 'r5_17']
    tiles = []
    for g in ids:
        fr = sh.frame(g, None, False)
        k = 7
        im = np.repeat(np.repeat(fr.rgba, k, 0), k, 1)
        bg = np.full(im.shape[:2] + (3,), (70, 110, 70), np.uint8)
        a = im[..., 3:4] / 255.0
        t = np.ascontiguousarray((im[..., [2, 1, 0]] * a + bg * (1 - a)).astype(np.uint8))
        dx, dy = sh.core_point(g)
        cx, cy = (fr.ax + dx / sh.scale) * k, (fr.ay - dy / sh.scale) * k
        cv2.circle(t, (int(cx), int(cy)), 9, (0, 255, 255), 2)
        for (qx, qy) in sh.thruster_points(g, None, False, -90):
            cv2.circle(t, (int((fr.ax + qx / sh.scale) * k), int((fr.ay - qy / sh.scale) * k)), 6, (255, 255, 0), 2)
        for (qx, qy) in sh.eye_points(g):
            cv2.circle(t, (int((fr.ax + qx / sh.scale) * k), int((fr.ay - qy / sh.scale) * k)), 5, (255, 0, 255), 2)
        cv2.putText(t, g, (4, 16), 0, 0.5, (255, 255, 255), 1)
        tiles.append(t)
    Hh = max(t.shape[0] for t in tiles)
    row = np.hstack([np.pad(t, ((0, Hh - t.shape[0]), (0, 6), (0, 0))) for t in tiles])
    cv2.imwrite(os.path.join(OUT, 'B_points_noyau_tuyeres.png'), row)
    print('  -> out/fxui/B_points_noyau_tuyeres.png (jaune = noyau, cyan = tuyères flamme vers le bas, magenta = yeux)')


# ------------------------------------------------------------------ 1. vue scanner v2
def scanner():
    N = 42 + 36 + 60
    D = Director(N); S = Stage(D)
    K = S.add('erzo', x=-60, face=1)
    M = S.add('metallix', x=70, face=-1)
    S.idle(M)
    roles = [('evan', ''), ('ink', ''), ('ashura', 'copie'), ('luna', 'copie'), ('erzo', 'cible'), ('hanane', ''), ('sasaki', ''), ('darky', ''), ('metallix', '')]

    def main():
        D.bg = dict(kind='world', variant='gold')
        cam = D.cam
        # plan 4 : insert scanner 1,4 s, verrouillage sur Erzo qui démarre sa course, fiche
        K.play('court_vite', loop='loop')
        cam.cut(cx=-40, cy=cam.cyg(5.5) + 6, z=5.5)
        D.go(D.move(K, dx=40, dur=42, e='lin'))
        S.scan(42, target=K, label='ERZO', lock_at=9, roles=roles, roles_label='COPIES 2/9',
               card=dict(threat='MENACE : NÉGLIGEABLE', t0=18), max_s=2.0)
        yield 42
        # plan 7 : torse, noyau éteint, « ANALYSE… AUCUNE DONNÉE » qui glitche, l'image saute 3 fois
        S.idle(M)
        cam.cut(cx=M.x, cy=M.y + 22, z=22.0)
        S.scan(36, target=None, msg=dict(text='ANALYSE', mode='analyse', then='AUCUNE DONNÉE', t_switch=14), glitch_at=(15, 23, 30), wave=True)
        yield 36
        # plan 17 : interface rouge sur l'image EN COULEURS (tint 0) : noyau qui s'allume, « DONNÉE COPIÉE »
        cam.cut(cx=M.x, cy=M.y + 22, z=20.0)
        cam.to(60, 'lin', z=21.5)
        S.core(M, 1.0, 10); S.eyes(M, 1.0, 8)
        S.scan(60, target=None, tint=0.0, copy=dict(label='VITESSE DU PROPRIÉTAIRE', who='evan', t0=6, fill=16), wave=False, gauge=False, radar=True, max_s=2.0)
        yield 60
    D.run(main())
    sheet(D, [0, 6, 10, 13, 16, 20, 26, 41], 'C_scanner_plan4_verrouillage.jpg', cols=4)
    png(D, 40, 'C_scanner_plan4_fiche.png')
    sheet(D, [42, 48, 55, 57, 60, 65, 72, 77], 'C_scanner_plan7_aucune_donnee.jpg', cols=4)
    png(D, 42 + 24, 'C_scanner_plan7_glitch.png')
    sheet(D, [78, 84, 88, 94, 100, 104, 112, 130], 'C_scanner_plan17_donnee_copiee.jpg', cols=4)
    png(D, 78 + 50, 'C_scanner_plan17_copiee.png')


# ------------------------------------------------------------------ 2. compteur de membres + kit Discord
def discord():
    N = 120
    D = Director(N); S = Stage(D)
    E = S.add('evan', x=-30, face=1); K = S.add('erzo', x=30, face=-1)
    S.idle(E); S.idle(K)

    def main():
        D.bg = dict(kind='world', variant='gold')
        D.cam.cut(cx=0, cy=D.cam.cyg(5), z=5)
        c = S.members(9)
        yield 20
        S.notify('metallix', 'a été copié : Ashura (Staff)', dur=80, role='intrus', title='Metallix')
        yield 30
        S.members_set(c, 8)
        S.notify('luna', 'a quitté le salon #général', dur=60, slot=1)
        yield 70
    D.run(main())
    sheet(D, [2, 22, 26, 40, 52, 56, 62, 100], 'D_discord_compteur_notifications.jpg', cols=4)
    png(D, 58, 'D_discord_pleine_taille.png')


# ------------------------------------------------------------------ 4. écran partagé en diagonale qui se brise
def split():
    N = 96
    D = Director(N); S = Stage(D)
    E = S.add('evan', x=-200, face=1)
    M = S.add('metallix', x=200, face=-1)
    S.idle(M)

    def main():
        D.bg = dict(kind='world', variant='gold')
        cam = D.cam
        L = D.panel(cx=E.x, z=7.0); R = D.panel(cx=M.x, z=7.0)
        L.follow(E, z=7.0, sp=0.35); R.follow(M, z=7.0, sp=0.35)
        D.split_diag(L, R, ang=7.0, white={0: 1}, show=[[E], [M]])
        E.play('sprint', loop='loop'); E.trail_n = 3; E.trail_sil = (255, 120, 30)
        M.pose('vol_horizontal', air=False)
        S.thrusters(M, 70, power=1.4)
        D.fx('trail', 70, 'under', attach=E, off=(0, E.mid), len=9, w=7, scheme='blue', alpha=0.8)
        D.fx('trail', 70, 'under', attach=M, off=(0, M.mid), len=9, w=7, scheme='red', alpha=0.8)
        D.go(D.split_set(40, push=0.55))
        D.go(D.move(E, x=20, dur=46, e='in'))
        D.go(D.move(M, x=-20, dur=46, e='in'))
        yield 44
        cam.cut(cx=0, cy=cam.cyg(5.0) + 4, z=5.0)
        D.split_break(dur=24, crack=2)
        D.sfx('puissance/verre/verre_fracas_01', 1.0)
        yield N
    D.run(main())
    sheet(D, [0, 1, 12, 30, 43, 44, 45, 47, 50, 54, 60, 70], 'E_ecran_partage_bris.jpg', cols=4)
    png(D, 30, 'E_ecran_partage.png')
    png(D, 48, 'E_bris_vitre.png')


# ------------------------------------------------------------------ 5. viseur bleu, lance d'énergie, propulseurs
def effets():
    N = 120
    D = Director(N); S = Stage(D)
    E = S.add('evan', x=-60, face=1)
    M = S.add('metallix', x=40, face=-1)
    S.idle(M)

    def main():
        D.bg = dict(kind='world', variant='gold')
        cam = D.cam
        cam.cut(cx=0, cy=cam.cyg(6.0) + 8, z=6.0)
        E.play('saute_monte', air=True); E.y = 22
        S.homing_lock(M, dur=26)
        yield 30                                        # 0-29 : viseur qui claque
        # lance d'énergie au-dessus de la paume, qui pivote pour viser au sol
        S.idle(E)
        E.y = 0
        M.pose('main_tendue')
        cam.cut(cx=M.x - 6, cy=M.y + 30, z=10.0)
        S.spear(M, dur=44, ang=90.0, ang_to=200.0, turn=(20, 32), length=40, form=14)
        yield 44
        # propulseurs : vol stationnaire puis départ horizontal
        cam.cut(cx=M.x, cy=M.y + 30, z=8.0)
        M.pose('vol', air=False); M.y = 16
        S.thrusters(M, 46, power=0.8)
        yield 20
        M.pose('vol_horizontal', air=False)
        M.face = -1
        D.go(D.move(M, dx=-40, dur=26, e='in'))
        cam.follow(M, z=8.0, sp=0.3)
        yield 26
    D.run(main())
    sheet(D, [0, 1, 2, 3, 4, 6, 12, 28], 'F_viseur_homing.jpg', cols=4)
    png(D, 4, 'F_viseur_homing_clac.png')
    sheet(D, [30, 34, 38, 42, 46, 52, 58, 70], 'F_lance_energie.jpg', cols=4)
    png(D, 70, 'F_lance_energie.png')
    sheet(D, [74, 80, 90, 96, 100, 106, 110, 118], 'F_propulseurs.jpg', cols=4)
    png(D, 84, 'F_propulseurs_vol.png')
    png(D, 112, 'F_propulseurs_depart.png')


# ------------------------------------------------------------------ 7. sous-titres
def soustitres():
    lines = [('metallix', 'Suivant.', 'bas'), ('erzo', "Laisse, j'm'en occupe.", 'bas'), ('erzo', 'ARRÊTE DE DIRE ÇA !!!', 'cri'),
             ('erzo', "J'suis même pas assez dans le combat…", 'bas'), ('evan', 'Ok. À moi, le grille-pain.', 'bas'), ('evan', '…Hein ?', 'bas'),
             ('darky', 'VAS-Y EVAN, DÉFONCE-LE !!!', 'bas'), ('metallix', 'Merci pour la vitesse.', 'bas'),
             ('ink', 'Il copie ce qui le touche. Un par un.', 'bas'), ('evan', 'Putain… elle est solide, la boîte de conserve.', 'bas'),
             ('luna', 'La vidéo était très bien je trouve.', 'bas'), ('hanane', 'Tout ça pour ça.', 'haut'), ('ashura', "Pourquoi t'as mis ça dans l'intro ?", 'haut'),
             ('sasaki', 'Je règle le problème !', 'bas')]
    N = len(lines) * 3
    D = Director(N); S = Stage(D)
    E = S.add('evan', x=0, face=1); S.idle(E)

    def main():
        D.bg = dict(kind='world', variant='gold')
        D.cam.cut(cx=0, cy=E.y + 26, z=16)
        for who, txt, pos in lines:
            S.sub(who, txt, dur=3, pos=pos)
            yield 3
    D.run(main())
    idx = [i * 3 + 1 for i in range(len(lines))]
    sheet(D, idx, 'G_sous_titres.jpg', cols=3, tw=640, th=360)
    png(D, 9 * 3 + 1, 'G_sous_titre_2_lignes.png')
    png(D, 6 * 3 + 1, 'G_sous_titre_darky.png')
    png(D, 2 * 3 + 1, 'G_sous_titre_cri.png')
    png(D, 12 * 3 + 1, 'G_sous_titre_haut.png')
    png(D, 0 * 3 + 1, 'G_sous_titre_metallix.png')


# ------------------------------------------------------------------ 8. petites voix : la voix part à l'image du sous-titre
def voix():
    N = 240
    D = Director(N); S = Stage(D)
    E = S.add('evan', x=0, face=1); S.idle(E)
    subs = []

    def main():
        D.cam.cut(cx=0, cy=D.cam.cyg(5), z=5)
        yield 10
        for who, txt, d in (('erzo', "Laisse, j'm'en occupe.", 0), ('darky', 'VAS-Y EVAN !!!', 0), ('evan', '…Hein ?', 4),
                            ('metallix', 'Suivant.', 0), ('ink', 'Un par un.', 0)):
            u = S.sub(who, txt, dur=24, delay=d, voice=1 if who == 'darky' else None)
            subs.append((who, u['t0']))
            yield 44                       # assez d'écart pour que la voix précédente (Metallix : ~1 s) soit finie
        yield N
    D.run(main())
    pk = os.path.join(OUT, 'voix.pk'); D.save(pk)
    wav = audio.mix_film(pk, os.path.join(OUT, 'voix_mix.wav'))
    import soundfile as sf
    y, sr = sf.read(wav, always_2d=True)
    env = np.abs(y).max(1)
    print('  sous-titre (image) -> début de la voix mesuré dans le mixage :')
    for who, f0 in subs:
        s0 = int(f0 / 30 * sr)
        seg = env[s0 - int(0.2 * sr): s0 + int(0.4 * sr)]
        on = np.argmax(seg > seg.max() * 0.1) - int(0.2 * sr)
        print(f'    {who:9s} image {f0:3d} ({f0 / 30:.3f} s) : voix à {on / sr * 1000:+.0f} ms ({on / sr * 30:+.2f} image)')
    # vérifie aussi l'image : le sous-titre est visible dès sa première image
    for who, f0 in subs:
        assert any(u[0] == 'subtitle' and u[1]['t'] == 0 for u in D.frames[f0]['ui']), who
    print('  sous-titres visibles (opacité 1) dès leur première image : ok')


SECTIONS = dict(echelles=echelles, lumiere=lumiere, scanner=scanner, discord=discord, split=split, effets=effets, soustitres=soustitres, voix=voix)

if __name__ == '__main__':
    todo = sys.argv[1:] or list(SECTIONS)
    for n in todo:
        t = time.time()
        print(f'== {n}')
        SECTIONS[n]()
        print(f'   ({time.time() - t:.1f} s)')
