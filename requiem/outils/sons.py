"""Sons et musiques libres, nettoyés et crédités. Chaque son du jeu a un ou plusieurs choix dans sons_choix.json ; un choix vient :
  - d'Openverse (openverse.org) : {id, url, title, creator, licence…} ;
  - d'une collection déjà téléchargée : {"local": chemin depuis SONS_LOCAL, title, creator, licence, page} ;
  - de la synthèse : {"synthese": fonction de sons_synthese.py, "graine": 1, "args": {…}} ;
  - d'un mélange : {"couches": [choix, choix…]} (chaque couche ramenée à la même force, puis g en dB, t en secondes).
Options d'un choix ou d'une couche : de, a (coupe, s), inv (à l'envers), r (vitesse et hauteur), ton (demi-tons), etire (durée ×), boucler ou tapis (durée tenue, s ; tapis tire les morceaux au sort), hp, lp, eq [[f, q, dB]…], net (débruitage, dB),
  sat (saturation), trem [Hz, profondeur], salle [durée, part, clarté], env [[s, gain]…], vie [Hz, dB] (houle au hasard), fi, fo (fondus, s), g, t ou pic (instant de son choc) ; et pour le son fini : l (longueur), x (fondu enchaîné d'une musique), kb (débit).
python sons.py cherche [nom…]   interroge Openverse pour chaque nom de sons_liste.py et garde les candidats en cache
python sons.py ecoute nom…      télécharge les meilleurs candidats et les mesure (durée, attaque, timbre) pour choisir
python sons.py fait [nom…]      (SONS_PROC processus, 2 par défaut) fabrique res/son/*.ogg, res/sons.json et js/credits.js d'après les choix de sons_choix.json
CACHE : dossier de travail (variable SONS_CACHE). Licences acceptées : CC0, domaine public, CC BY."""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request, urllib.error
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(ICI); C = os.environ.get('SONS_CACHE') or os.path.join(ICI, '.sons'); os.makedirs(C + '/api', exist_ok=True); os.makedirs(C + '/brut', exist_ok=True)
sys.path.insert(0, ICI); from sons_liste import LISTE
API = 'https://api.openverse.org/v1/audio/'; LIC = 'cc0,pdm,by'; SR = 48000; CHOIX = os.path.join(ICI, 'sons_choix.json'); LOCAL = os.environ.get('SONS_LOCAL') or '/home/user'
def va(u, essais=4):
    for k in range(essais):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'jeu-libre/1.0'}), timeout=40) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and k < essais - 1: time.sleep(float(e.headers.get('Retry-After') or 0) or 20 * (k + 1)); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if k == essais - 1: raise
            time.sleep(3 * (k + 1))
def requete(q, **o):
    p = {'q': q, 'license': LIC, 'page_size': 20, 'mature': 'false', **o}; f = os.path.join(C, 'api', re.sub(r'\W+', '_', q + '_' + '_'.join(f'{k}{v}' for k, v in sorted(o.items())))[:120] + '.json')
    if not os.path.exists(f): d = va(API + '?' + urllib.parse.urlencode(p)); open(f, 'wb').write(d); time.sleep(3.2)  # 20 demandes par minute au plus
    return json.load(open(f)).get('results', [])
def candidats(nom):
    d = LISTE[nom]; vus, L = set(), []; lo, hi = d.get('d', (.05, 12))
    for qi, q in enumerate(d['q']):
        for k, x in enumerate(requete(q, **({'length': d['long']} if d.get('long') else {}))):
            if x['id'] in vus or not x.get('url'): continue
            vus.add(x['id']); du = (x.get('duration') or 0) / 1000; t = (x.get('title') or '').lower(); mots = q.lower().split(); tags = {(g.get('name') or '').lower() for g in x.get('tags') or []}
            s = 3 - qi * .5 - k * .07 + sum(m in t for m in mots) * .8 + sum(m in tags for m in mots) * .3 - (2.5 if du and not lo * .8 <= du <= hi * 1.6 else 0) + (.3 if x.get('license') == 'cc0' else 0) - (3 if re.search(r'music loop|voice|speech|podcast|remix|8.?bit|chiptune|retro|pixel|arcade', t) and not d.get('mus') else 0) - (6 if re.search(r'8.?bit|chiptune|retro game|pixel', t + ' ' + ' '.join(tags)) else 0)
            L.append((s, x))
    return [x for s, x in sorted(L, key=lambda a: -a[0])]
def brut(x):
    f = os.path.join(C, 'brut', x['id'] + '.' + ((x.get('filetype') or 'mp3').split('/')[-1][:5]))
    if not os.path.exists(f): open(f + '.t', 'wb').write(va(x['url'])); os.replace(f + '.t', f); time.sleep(.4)
    return f
def lis(f, st=1): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(st), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); return np.frombuffer(r.stdout, 'f4').reshape(-1, st).copy()
def enveloppe(a, n=480): m = np.abs(a).max(1); k = len(m) // n; return m[:k * n].reshape(k, n).max(1) if k else m[:1]
def mesure(a):
    m = a.mean(1); e = enveloppe(a); p = e.max() + 1e-9; on = np.nonzero(e > p * .05)[0]; F = np.abs(np.fft.rfft(m[:SR * 8] * np.hanning(len(m[:SR * 8])))) ** 2; fr = np.fft.rfftfreq(len(m[:SR * 8]), 1 / SR); cen = (F * fr).sum() / (F.sum() + 1e-12); pics = int(((e[1:-1] > .35 * p) & (e[1:-1] >= e[:-2]) & (e[1:-1] > e[2:]) & (e[1:-1] > 1.6 * np.convolve(e, np.ones(9) / 9, 'same')[1:-1])).sum())
    return dict(duree=round(len(a) / SR, 2), debut=round(on[0] / 100, 2) if len(on) else 0, utile=round((on[-1] - on[0]) / 100, 2) if len(on) else 0, attaque=round((int(e.argmax()) - (on[0] if len(on) else 0)) / 100, 2), centre=int(cen), grave=round(float(F[fr < 200].sum() / (F.sum() + 1e-12)), 2), aigu=round(float(F[fr > 5000].sum() / (F.sum() + 1e-12)), 2), coups=pics, crete=round(float(p), 2), rms=round(float(np.sqrt((m * m).mean())), 3), fond=round(float(np.percentile(e, 10) / p), 3))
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
        a = lis(os.path.join(LOCAL, c['local']) if c.get('local') else brut(c), st); de, a_ = c.get('de'), c.get('a')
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
def niveau(a, prof=.5):  # musique : les creux et les bosses se rapprochent lentement, le mouvement reste
    m = pondere(a.mean(1).astype('f8')); h = SR // 2; k = max(1, len(m) // h); z = np.sqrt((m[:k * h].reshape(k, h) ** 2).mean(1)) + 1e-6; y = np.convolve(np.pad(z ** 2, 4, 'edge'), np.ones(9) / 9, 'valid') ** .5; ref = np.percentile(y, 70); g = np.clip((ref / y) ** prof, .5, 2.2); g = np.convolve(np.pad(g, 3, 'edge'), np.hanning(9)[1:-1] / np.hanning(9)[1:-1].sum(), 'valid'); return a * np.interp(np.arange(len(a)), (np.arange(k) + .5) * h, g)[:, None]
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
    if d.get('mus'): a = niveau(a, c.get('niv', .5)); g = .11 / force(a, .4)
    else: g = (.11 if boucle else .2) / force(a) * 10 ** (c.get('gf', 0) / 20); g = min(g, 2 * .89 / (np.abs(a).max() + 1e-9))
    return limite(a * g)
def feuilles(c): return [f for k in c['couches'] for f in feuilles(k)] if c.get('couches') else [c]
def un(n):
    d = LISTE[n]; C_ = json.load(open(CHOIX))[n]; fs = []
    for i, c in enumerate(C_):
        a = traite(c, d); o = f'{n}{"_" + str(i + 1) if len(C_) > 1 else ""}.ogg'; q = c.get('kb') or (80 if d.get('mus') else 72 if d.get('st') else 48 if d.get('boucle') else 56)
        for _ in range(3):  # le codec dépasse parfois la crête : on relit et on baisse
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(a.shape[1]), '-i', '-', '-c:a', 'libopus', '-b:a', f'{q}k', '-map_metadata', '-1', '-fflags', '+bitexact', f'{R}/res/son/{o}'], input=a.astype('f4').tobytes(), check=True); pk = np.abs(lis(f'{R}/res/son/{o}', a.shape[1])).max()
            if pk <= .955: break
            a = a * (.94 / pk)
        fs.append(o)
    return n, {'f': fs[0] if len(fs) == 1 else fs, **({'boucle': 1} if d.get('boucle') else {}), **({'flux': 1} if d.get('mus') else {}), **({'x': C_[0]['x']} if C_[0].get('x') else {}), **{k: d[k] for k in ('v', 'r', 'var', 'portee', 'echo') if k in d}}
def fait(noms):
    from multiprocessing import Pool; ch = json.load(open(CHOIX)); T = json.load(open(R + '/res/sons.json')) if os.path.exists(R + '/res/sons.json') else {}; os.makedirs(R + '/res/son', exist_ok=True)
    def ecris():
        J = {n: T[n] for n in sorted(T) if n in ch}; f = R + '/res/sons.json'; json.dump(J, open(f + '.t', 'w'), ensure_ascii=False, separators=(',', ':')); os.replace(f + '.t', f); return J
    with Pool(int(os.environ.get('SONS_PROC') or 2)) as p:
        for n, t in p.imap_unordered(un, noms or list(ch)): T[n] = t; ecris(); print(n, len(t['f']) if isinstance(t['f'], list) else 1, flush=True)
    T = ecris(); utiles = {f for t in T.values() for f in ([t['f']] if isinstance(t['f'], str) else t['f'])}
    for f in os.listdir(R + '/res/son'):
        if f not in utiles: os.remove(f'{R}/res/son/{f}')
    credits(ch)
def credits(ch):
    A = {}
    for n in ch:
        for v in ch[n]:
            for c in feuilles(v):
                if c.get('creator') or c.get('licence'): A.setdefault((c.get('creator') or 'anonyme', c['licence'], c.get('via') or ''), set()).add(re.sub(r'\.(wav|mp3|ogg|flac|aiff?)$', '', c.get('lot') or c['title'] or '?', flags=re.I))
    base = ['Univers : Kaatieverse, le RP et ses joueurs.', 'Inspiré de Fundamental Paper Education.', 'Moteur : three.js, three-mesh-bvh (licence MIT).', 'Capture de mouvement : Carnegie Mellon University (mocap.cs.cmu.edu).', 'Polices : Londrina Solid, Kalam (licence OFL).', 'Sons et musiques libres, coupés, mélangés et retouchés pour le jeu ; le reste est fabriqué par synthèse. Licences : creativecommons.org (CC0 1.0, CC BY 3.0, CC BY 4.0).']
    L = [f'{a} ({l}{", " + w if w else ""}) : {", ".join(sorted(t))}' for (a, l, w), t in sorted(A.items(), key=lambda x: x[0][0].lower())]
    open(R + '/js/credits.js', 'w').write('// Remplie par outils/sons.py : auteurs des sons et musiques libres.\nexport const CREDITS = ' + json.dumps(base + L, ensure_ascii=False, indent=1) + ';\n')
def fiche(x): return {'id': x['id'], 'title': x['title'], 'creator': x.get('creator'), 'licence': ('CC0' if x['license'] == 'cc0' else 'domaine public' if x['license'] == 'pdm' else f"CC {x['license'].upper()} {x.get('license_version') or ''}").strip(), 'page': x.get('foreign_landing_url'), 'url': x['url'], 'filetype': x.get('filetype')}
if __name__ == '__main__':
    quoi, noms = sys.argv[1], sys.argv[2:]
    if quoi == 'cherche':
        for n in noms or LISTE: L = candidats(n); print(n, len(L), '|', ' ; '.join(f"{(x['title'] or '')[:34]} {(x.get('duration') or 0) / 1000:.1f}s" for x in L[:5]), flush=True)
    elif quoi == 'ecoute':
        for n in noms:
            for x in candidats(n)[:LISTE[n].get('k', 6)]:
                try: print(n, x['id'][:8], repr((x['title'] or '')[:40]), x['license'], json.dumps(mesure(lis(brut(x)))), flush=True)
                except Exception as e: print(n, x['id'][:8], 'raté', str(e)[:80])
    elif quoi == 'prend':  # sons.py prend nom id8[:de-a] … : inscrit le choix
        ch = json.load(open(CHOIX)) if os.path.exists(CHOIX) else {}; n = noms[0]; L = {x['id'][:8]: x for x in candidats(n)}; ch[n] = []
        for z in noms[1:]: i, _, k = z.partition(':'); c = fiche(L[i]); [c.__setitem__(a.split('=')[0], float(a.split('=')[1])) for a in k.split(',') if a]; ch[n].append(c)
        json.dump(ch, open(CHOIX, 'w'), ensure_ascii=False, indent=1)
    elif quoi == 'fait': fait(noms)
    elif quoi == 'credits': credits(json.load(open(CHOIX)))
