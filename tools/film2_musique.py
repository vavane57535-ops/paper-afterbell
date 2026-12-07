#!/usr/bin/env python3
"""Carte des temps forts d'une musique (pour caler les combats) -> <musique>.beats.json + résumé compact.
usage : python3 -I tools/film2_musique.py assets/music/film2/*.mp3"""
import sys, json, os
import numpy as np, librosa

BARS = ' ▁▂▃▄▅▆▇█'
for f in sys.argv[1:]:
    y, sr = librosa.load(f, sr=22050, mono=True)
    dur = len(y) / sr
    hop = 512
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    tempo, bt = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=hop)
    beats = librosa.frames_to_time(bt, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=hop, backtrack=False)
    st = oenv[on]; thr = np.percentile(st, 80) if len(st) else 0
    forts = [(round(float(librosa.frames_to_time(o, sr=sr, hop_length=hop)), 3), round(float(s / (st.max() + 1e-9)), 2))
             for o, s in zip(on, st) if s >= thr]
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
    n = int(np.ceil(dur))
    e1 = np.array([rms[(t >= i) & (t < i + 1)].mean() if ((t >= i) & (t < i + 1)).any() else 0 for i in range(n)])
    e1 = e1 / (np.percentile(e1, 98) + 1e-9); e1 = np.clip(e1, 0, 1)
    # sections : changements nets d'énergie (moyenne glissante 4 s)
    sm = np.convolve(e1, np.ones(4) / 4, mode='same')
    lvl = np.digitize(sm, [0.18, 0.45, 0.72])            # 0 silence/calme, 1 moyen, 2 fort, 3 très fort
    secs = []; a = 0
    for i in range(1, n + 1):
        if i == n or lvl[i] != lvl[a]:
            if secs and i - a < 4: secs[-1][1] = i          # trop court : fusionne
            else: secs.append([a, i, int(round(np.median(lvl[a:i])))])
            a = i
    noms = ['calme', 'moyen', 'fort', 'très fort']
    out = dict(fichier=os.path.relpath(f), duree_s=round(dur, 2), bpm=round(float(np.atleast_1d(tempo)[0]), 1),
               beats=[round(float(b), 3) for b in beats], onsets_forts=forts,
               energie_par_s=[round(float(v), 2) for v in e1],
               sections=[dict(debut=s[0], fin=s[1], niveau=noms[s[2]]) for s in secs])
    json.dump(out, open(os.path.splitext(f)[0] + '.beats.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{os.path.basename(f)} : {dur:.0f} s, {out["bpm"]} bpm, {len(beats)} temps, {len(forts)} attaques fortes')
    print('  énergie/2s : ' + ''.join(BARS[int(round(v * 8))] for v in e1[::2]))
    print('  sections : ' + ' | '.join(f'{s[0]}-{s[1]} {noms[s[2]]}' for s in secs))
