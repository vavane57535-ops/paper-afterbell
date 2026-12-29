"""Découpe, filtres, mélange, boucles sans couture et mise à niveau. Options d’une couche : de, a, inv, r, ton, etire, boucler, tapis, net, hp, lp, eq, sat, trem, salle, env, vie, fi, fo, g (dB), t (s), pic (instant de son choc)."""
import os, subprocess
import numpy as np
SR = 48000; LOCAL = os.environ.get("SONS_LOCAL") or "/home/user"
def lis(f, st=1): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(st), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); return np.frombuffer(r.stdout, 'f4').reshape(-1, st).copy()
def enveloppe(a, n=480): m = np.abs(a).max(1); k = len(m) // n; return m[:k * n].reshape(k, n).max(1) if k else m[:1]
def ff(a, F): return a if not F else np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(a.shape[1]), '-i', '-', '-af', ','.join(F), '-f', 'f32le', '-'], input=a.astype('f4').tobytes(), capture_output=True, check=True).stdout, 'f4').reshape(-1, a.shape[1]).copy()
def pondere(m): from scipy.signal import lfilter as l; return l([1, -2, 1], [1, -1.99004745483398, .99007225036621], l([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], m))  # ce que l'oreille entend (ITU-R BS.1770)
def force(a, w=.05):  # niveau des instants forts (fenêtres de 50 ms), pondéré comme l'oreille
    m = pondere(a.mean(1).astype('f8')); w = int(w * SR); m = np.pad(m, (0, max(0, w - len(m)))); k = np.concatenate([[0.], np.cumsum(m * m)]); z = np.sqrt(np.maximum(0, k[w:] - k[:-w]) / w); return float(np.percentile(z, 95)) + 1e-9
def limite(a, lim=.89):  # crêtes retenues sans distorsion (regard en avant de 3 ms)
    from scipy.ndimage import minimum_filter1d as mi; from scipy.signal import oaconvolve as oa; m = np.abs(a).max(1)
    if m.max() <= lim: return a
    k = 289; g = mi(np.minimum(1, lim / np.maximum(m, 1e-9)), k); w = np.hanning(k // 2 * 2 + 1)[1:-1]; g = np.minimum(oa(np.pad(g, len(w) // 2, 'edge'), w / w.sum(), 'valid'), mi(np.minimum(1, lim / np.maximum(m, 1e-9)), 3)); return a * g[:, None]
def couche(c, d, st=1):  # une prise, une synthèse ou un mélange → son prêt à poser
    import sons_synthese as Y
    if c.get('couches'):
        P = []; 
        for k in c['couches']:
            a = couche(k, d, st); a = a * (.2 / force(a) * 10 ** (k.get('g', 0) / 20)); i = int(k.get('t', 0) * SR)
            if k.get('pic') is not None:  # le choc de la prise tombe à cet instant, l'élan d'avant est coupé
                i = int(k['pic'] * SR) - int(np.abs(a).max(1).argmax())
                if i < 0: a = a[-i:].copy(); a[:96] *= np.linspace(0, 1, 96)[:len(a), None]; i = 0
            P.append((i, a))
        o = np.zeros((max(i + len(a) for i, a in P), st), 'f4')
        for i, a in P: o[i:i + len(a)] += a
        a = o
    elif c.get('synthese'): a = Y.fait(c['synthese'], c.get('graine', 0), **c.get('args', {})); a = a[:, None] if a.ndim == 1 else a; a = np.repeat(a, st, 1) if a.shape[1] < st else a[:, :st]
    else:
        a = lis(os.path.join(LOCAL, c['local']), st); de, a_ = c.get('de'), c.get('a')
        if de is not None or a_ is not None: a = a[int((de or 0) * SR):int(a_ * SR) if a_ else None]
        if de is None and not d.get('mus'): e = enveloppe(a, 240); p = e.max(); on, fin = np.nonzero(e > p * .03)[0], np.nonzero(e > p * .008)[0]; a = a[max(0, on[0] * 240 - 120):min(len(a), (fin[-1] + 3) * 240)] if len(on) else a
    if c.get('boucler') and len(a) < c['boucler'] * SR:  # tient la durée en s'enchaînant à elle-même
        x = min(len(a) // 4, SR); t = np.linspace(0, np.pi / 2, x)[:, None]; o = a
        while len(o) < c['boucler'] * SR: o = np.concatenate([o[:-x], o[-x:] * np.cos(t) + a[:x] * np.sin(t), a[x:]])
        a = o[:int(c['boucler'] * SR)]
    if c.get('tapis') and len(a) < c['tapis'] * SR:  # matière continue : morceaux tirés au sort et fondus, jamais deux fois la même boucle
        r = np.random.default_rng(len(a) + int(c['tapis'])); x = int(min(.7, len(a) / SR * .2) * SR); t = np.linspace(0, np.pi / 2, x)[:, None]; m = lambda: int(min(len(a), r.uniform(1.8, 3.2) * SR)); p0 = 0; k = m(); o = a[:k].copy(); o_ = [o]
        while sum(map(len, o_)) < c['tapis'] * SR + x:
            k = m(); Q = [int(r.integers(0, max(1, len(a) - k + 1))) for _ in range(6)]; q = max(Q, key=lambda z: abs(z - p0)); p0 = q; b = a[q:q + k].copy(); b[:x] = b[:x] * np.sin(t) + o_[-1][-x:] * np.cos(t); o_[-1] = o_[-1][:-x]; o_.append(b)
        a = np.concatenate(o_)[:int(c['tapis'] * SR)]
    if c.get('inv'): a = a[::-1].copy()
    F = []
    if c.get('r'): F.append(f"asetrate={int(SR * c['r'])},aresample={SR}")
    if c.get('ton') or c.get('etire'): F.append(f"rubberband=tempo={1 / (c.get('etire') or 1)}:pitch={2 ** ((c.get('ton') or 0) / 12)}:formant={'preserved' if c.get('formant') else 'shifted'}")
    if c.get('net'): F.append(f"afftdn=nr={c['net']}:nf={c.get('nf', -40)}")
    if c.get('hp'): F.append(f"highpass=f={c['hp']}")
    if c.get('lp'): F.append(f"lowpass=f={c['lp']},lowpass=f={c['lp'] * 1.4}")
    for f, q, g in c.get('eq', []): F.append(f'equalizer=f={f}:t=q:w={q}:g={g}')
    a = ff(a, F)
    if c.get('sat'): a = np.stack([Y.sature(a[:, k], c['sat']) for k in range(a.shape[1])], 1)
    if c.get('trem'): h, p = c['trem']; a = a * (1 - p * (.5 + .5 * np.sin(2 * np.pi * h * np.arange(len(a)) / SR + 1.6)))[:, None]
    if c.get('vie'): h, p = c['vie']; a = a * (10 ** (np.clip(Y.lent(np.random.default_rng(len(a) + int(h * 1000) + sum(map(ord, c.get('title', '')))), len(a), h), -2, 1.6) * p / 20))[:, None]
    if c.get('env'): a = a * np.interp(np.arange(len(a)) / SR, *zip(*c['env']))[:, None]
    if c.get('salle'): u, p, q = c['salle']; a = np.stack([Y.salle(a[:, k], u, p, q) for k in range(a.shape[1])], 1)
    for k, sens in (('fi', 1), ('fo', -1)):
        if c.get(k): n = min(len(a), int(c[k] * SR)); f = np.linspace(0, 1, n)[:, None] ** 1.5; a = a.copy(); a[:n] = a[:n] * f if sens > 0 else a[:n]; a[len(a) - n:] = a[len(a) - n:] * f[::-1] if sens < 0 else a[len(a) - n:]
    return a.astype('f4')
def traite(c, d):
    st = 2 if d.get('mus') or d.get('st') else 1; a = couche({k: v for k, v in c.items() if k != 'fo'}, d, st); L = c.get('l') or d.get('l'); boucle = d.get('boucle') and not d.get('mus')
    if d.get('mus') and c.get('de') is None: e = enveloppe(a, 2400); on = np.nonzero(e > np.percentile(e, 90) * .012)[0]; a = a[max(0, on[0] * 2400 - 480):(on[-1] + 2) * 2400]
    if not d.get('mus') and not boucle: e = enveloppe(a, 48); on = np.nonzero(e > e.max() * .018)[0]; a = a[max(0, on[0] * 48 - 96):] if len(on) else a  # le son part tout de suite
    if L and len(a) > L * SR: a = a[:int((L + (2.5 if boucle else 0)) * SR)]
    a = ff(a, [f"highpass=f={d.get('hp') or (25 if d.get('mus') else 32)}"] + ([f"lowpass=f={d['lp']}"] if d.get('lp') and not c.get('lp') else []))
    if boucle:  # la fin se fond dans le début : aucune couture
        x = int(min(2.5, len(a) / SR * .25) * SR); t = np.linspace(0, 1, x)[:, None]; b = a[:-x].copy(); b[:x] = a[:x] * np.sin(t * np.pi / 2) + a[-x:] * np.cos(t * np.pi / 2); a = b
        if not c.get('fixe'):  # la boucle commence à son instant le plus calme, sur un passage par zéro : le codec n'y laisse pas de clic
            e = np.convolve(np.concatenate([a, a[:960]]).sum(1) ** 2, np.ones(960), 'valid')[:len(a)]; i = (int(e.argmin()) + 480) % len(a); m = a[:, 0]; j = i + int(np.abs(m[i:i + 480] if i + 480 < len(a) else m[i:]).argmin()); a = np.roll(a, -j, 0)
    else: n = min(len(a), int((c.get('fo') or d.get('fo') or (.05 if d.get('mus') else min(.25, len(a) / SR * .3))) * SR)); a[len(a) - n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; k = min(d.get('mus') and 960 or 48, len(a)); a[:k] *= np.linspace(0, 1, k)[:, None]
    g = (.11 if boucle else .2) / force(a) * 10 ** (c.get('gf', 0) / 20); g = min(g, 2 * .89 / (np.abs(a).max() + 1e-9))
    return limite(a * g)
def feuilles(c): return [f for k in c['couches'] for f in feuilles(k)] if c.get('couches') else [c]
