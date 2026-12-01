"""Repère les sons qui « sonnent synthétiques » (tons purs) dans un catalog.json de assets/sfx et les marque « a_eviter ».

  python3 -I tools/tonalite_sons.py                       mesure et marque assets/sfx/tech/catalog.json
  python3 -I tools/tonalite_sons.py --mesure fichier.wav  mesure seulement (affiche) des fichiers quelconques
  python3 -I tools/tonalite_sons.py --sec assets/sfx/x/catalog.json   mesure un autre catalogue sans rien écrire

Mesure TRAME PAR TRAME (un bip qui change de note reste un ton pur à chaque instant), après passe-haut 100 Hz, sur les
trames actives (à 25 dB de la plus forte), moyennes pondérées par l'énergie (STFT 4096 points à 48 kHz) :
   sin  = part de l'énergie de la trame à ±1,5 % de sa raie la plus forte                     (sinus pur -> ~1)
   harm = part de l'énergie sur les harmoniques k*f0 (k = 1..24, ±1,2 %) du meilleur f0         (bip carré, buzzer -> ~1)
   plat = platitude spectrale médiane des trames (moyenne géométrique / arithmétique)          (bruit -> 0,1-0,5 ; ton pur -> < 0,001)
Règle (honnête, mesurée) :
   sin >= 0,85                          -> a_eviter = « sonne comme un sinus pur »
   harm >= 0,85 et plat < 0,005         -> a_eviter = « sonne comme un sinus pur (ton électronique : une note et ses
                                           harmoniques, sans bruit) »
La mesure est écrite dans _controle.tonalite de chaque entrée. Une marque « a_eviter » déjà présente n'est jamais retirée.
Le film refuse tout son marqué « a_eviter » (scenes/essai.py, sfx()).
"""
import os, sys, json
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt, stft

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX = os.path.join(ROOT, 'assets', 'sfx')
SIN_PUR = 'sonne comme un sinus pur'
TON_ELEC = 'sonne comme un sinus pur (ton électronique : une note et ses harmoniques, sans bruit)'


def analyse(path):
    x, sr = sf.read(path, dtype='float64', always_2d=True)
    m = x.mean(1)
    if len(m) < 4096: m = np.pad(m, (0, 4096 - len(m)))
    m = sosfiltfilt(butter(4, 100, 'high', fs=sr, output='sos'), m)
    f, t, Z = stft(m, fs=sr, nperseg=4096, noverlap=3072)
    P = (np.abs(Z) ** 2)[f > 100]; f = f[f > 100]
    e = P.sum(0)
    act = np.where(e > e.max() * 10 ** (-25 / 10))[0]
    df = f[1] - f[0]
    sins, harms, w, plats = [], [], [], []
    for j in act:
        col = P[:, j]; tot = col.sum() + 1e-30

        def eb(fc, rel):
            i0 = max(0, int((fc * (1 - rel) - f[0]) / df) - 1); i1 = int((fc * (1 + rel) - f[0]) / df) + 2
            return col[i0:i1].sum()
        order = np.argsort(col)[::-1][:4]
        sins.append(eb(f[order[0]], 0.015) / tot)
        best = 0.0
        for i in order:
            for dv in (1, 2, 3):
                f0 = f[i] / dv
                if f0 < 90: continue
                h = sum(eb(k * f0, 0.012) for k in range(1, 25) if k * f0 < sr / 2 - 300)
                best = max(best, h / tot)
        harms.append(best); w.append(tot)
        plats.append(np.exp(np.mean(np.log(col + 1e-30))) / (col.mean() + 1e-30))
    w = np.array(w); w = w / w.sum()
    return dict(sin=round(float(np.dot(sins, w)), 3), harm=round(float(np.dot(harms, w)), 3), plat=round(float(np.median(plats)), 5))


def verdict(a):
    if a['sin'] >= 0.85: return SIN_PUR
    if a['harm'] >= 0.85 and a['plat'] < 0.005: return TON_ELEC
    return None


def main():
    args = sys.argv[1:]
    if args and args[0] == '--mesure':
        for p in args[1:]:
            a = analyse(p); print(f"sin={a['sin']:.2f} harm={a['harm']:.2f} plat={a['plat']:.5f} {verdict(a) or ''}  {p}")
        return
    write = not (args and args[0] == '--sec')
    cj = args[1] if args and args[0] == '--sec' else (args[0] if args else os.path.join(SFX, 'tech', 'catalog.json'))
    items = json.load(open(cj, encoding='utf-8'))
    marked = []
    for it in items:
        p = os.path.join(SFX, it['fichier'])
        if not os.path.exists(p): continue
        a = analyse(p)
        it.setdefault('_controle', {})['tonalite'] = dict(a, methode='tools/tonalite_sons.py (trame par trame, passe-haut 100 Hz)')
        v = verdict(a)
        if v and not it.get('a_eviter'):
            it['a_eviter'] = v
        if it.get('a_eviter'): marked.append((it['fichier'], a, it['a_eviter']))
    for fch, a, v in sorted(marked, key=lambda r: -r[1]['sin']):
        print(f"  à éviter  sin={a['sin']:.2f} harm={a['harm']:.2f} plat={a['plat']:.5f}  {fch}")
    print(f'{len(marked)} sons à éviter sur {len(items)} ({os.path.relpath(cj, ROOT)})')
    if write:
        s = json.dumps(items, ensure_ascii=False, indent=1)
        open(cj, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    main()
