"""Rendu de fumée du moteur (≈5,5 s, 1920x1080, 30 i/s) : Evan et Erzo face à face sur le décor peint « gold »,
plan large qui avance, gros plan de dialogue, coup de pied d'Evan (contact au pixel, images d'impact, flash,
arrêt sur image, tremblement), réponse d'Erzo.

  python3 -I engine/exemples/engine_smoke.py            -> out/engine_smoke.mp4 + out/engine_smoke_*.png

Ids pris directement dans assets/sprites/<clé>/boxes.json (pas encore de catalogue) en regardant contact_pNN.png :
  Evan : r0_0 debout · r13_18..r13_22 coup de pied (impact = r13_21, pied tendu) · r9_1 touché
  Erzo : r0_0 garde (poings levés) · r15_20 touché (projeté en arrière)
"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from engine.director import Director
from engine.moves import Stage
from engine import paths, audio, rtool, render_all

N = 165                       # 5,5 s
OUT = os.path.join(paths.OUT, 'engine_smoke')
MUSIQUE = os.path.join(paths.MUSIC, 'evan_erzo_vs_metallix_3m32.wav')
DROP = 118.5                  # temps fort de la musique (le « drop ») calé sur l'impact


def build():
    D = Director(N)
    S = Stage(D)
    E = S.add('evan', x=-46, face=1)
    K = S.add('erzo', x=46, face=-1)
    S.set_kit(E, idle='r0_0', guard='r0_0', hurt='r9_1')
    S.set_kit(K, idle='r0_0', guard='r0_0', hurt='r15_20')
    S.define_move(E, 'coup_de_pied', anim='r13_18-22', contact=3, fps=18, power=4, snd='kick')

    def main():
        cam = D.cam
        D.bg = dict(kind='world', variant='gold')
        S.idle(E); S.idle(K, guard=True)
        D.fx('motes', N, 'top', kind='leaf', n=14, wind=(10, 1.2), alpha=0.85)
        # plan 1 : plan large, la caméra avance doucement
        cam.cut(cx=0, cy=cam.cyg(4.0), z=4.0)
        cam.to(40, 'io', z=4.8, cy=cam.cyg(4.8))
        yield 10
        # plan 2 : gros plan sur Evan qui parle
        S.sub('evan', "T'es prêt à perdre, Erzo ?", dur=46)
        yield from S.closeup(E, 46, z=16.0, part='face', roll=2.0, push=1.06)
        # plan 3 : retour au plan large, la caméra suit les deux
        cam.follow(E, K, zmin=3.6, zmax=6.5, sp=0.22, sz=0.16, padx=40)
        yield 6
        yield from S.strike(E, K, 'coup_de_pied', 'hit', kb=dict(kind='slide', dist=38, dur=16))
        S.idle(E)
        yield 10
        # plan 4 : Erzo encaisse et répond (gros plan)
        S.sub('erzo', 'Même pas mal.', dur=40)
        yield from S.closeup(K, 40, z=16.0, part='face', roll=-2.0, push=1.05)
        cam.cut(cx=(E.x + K.x) / 2, cy=cam.cyg(4.6), z=4.6)
        cam.to(N - D.f, 'lin', z=4.9, cy=cam.cyg(4.9))
        yield N

    D.run(main())
    return D


if __name__ == '__main__':
    t = time.time()
    D = build()
    pk = OUT + '.pk'
    D.save(pk)
    imp = min(f for k, f in D.marks.items() if k.startswith('contact_'))
    print(f'construction : {len(D.frames)} images, {len(D.audio)} évènements audio, impact à l\'image {imp} ({time.time() - t:.1f} s)')
    # son : musique calée pour que son temps fort tombe sur l'impact, petites voix ; bruitages résolus si la bibliothèque existe
    wav = audio.mix_film(pk, OUT + '_mix.wav', music=MUSIQUE, music_start=DROP - imp / 30.0, lufs=-15.0)
    # images de contrôle pleine taille
    dls = rtool.load(pk)['frames']
    shots = [4, 30, imp - 3, imp, imp + 1, imp + 4, imp + 14, 110, 158]
    t = time.time()
    rtool.pngs(dls, shots, OUT)
    print(f'{len(shots)} PNG en {time.time() - t:.1f} s ({(time.time() - t) / len(shots):.2f} s/image, cache du décor compris)')
    render_all.render_film(pk, OUT + '.mp4', workers=2, chunk=55, crf=18, audio=wav, force=True)
