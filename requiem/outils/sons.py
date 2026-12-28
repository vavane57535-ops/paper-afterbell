"""Sons et musiques libres, trouvés sur Openverse (openverse.org), nettoyés et crédités.
python sons.py cherche [nom…]   interroge Openverse pour chaque nom de sons_liste.py et garde les candidats en cache
python sons.py ecoute nom…      télécharge les meilleurs candidats et les mesure (durée, attaque, timbre) pour choisir
python sons.py fait [nom…]      fabrique res/son/*.ogg, res/sons.json et js/credits.js d'après les choix de sons_choix.json
CACHE : dossier de travail (variable SONS_CACHE). Licences acceptées : CC0, domaine public, CC BY."""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request, urllib.error
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(ICI); C = os.environ.get('SONS_CACHE') or os.path.join(ICI, '.sons'); os.makedirs(C + '/api', exist_ok=True); os.makedirs(C + '/brut', exist_ok=True)
sys.path.insert(0, ICI); from sons_liste import LISTE
API = 'https://api.openverse.org/v1/audio/'; LIC = 'cc0,pdm,by'; SR = 48000; CHOIX = os.path.join(ICI, 'sons_choix.json')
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
def traite(f, d, c):
    st = 2 if d.get('mus') or d.get('st') else 1; a = lis(f, st); de, a_ = c.get('de'), c.get('a')
    if de is not None or a_ is not None: a = a[int((de or 0) * SR):int(a_ * SR) if a_ else None]
    elif not d.get('mus'): e = enveloppe(a); p = e.max(); on = np.nonzero(e > p * .03)[0]; a = a[max(0, on[0] * 480 - 240):min(len(a), (on[-1] + 2) * 480)] if len(on) else a
    L = c.get('l') or d.get('l');
    if L and len(a) > L * SR: a = a[:int((L + (2.5 if d.get('boucle') else 0)) * SR)]
    filtres = []
    if c.get('r'): filtres.append(f"asetrate={int(SR * c['r'])},aresample={SR}")
    filtres.append(f"highpass=f={c.get('hp') or d.get('hp') or 30}")
    if c.get('lp') or d.get('lp'): filtres.append(f"lowpass=f={c.get('lp') or d.get('lp')}")
    if c.get('net'): filtres.append(f"afftdn=nr={c['net']}")
    if filtres: r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(st), '-i', '-', '-af', ','.join(filtres), '-f', 'f32le', '-'], input=a.astype('f4').tobytes(), capture_output=True, check=True); a = np.frombuffer(r.stdout, 'f4').reshape(-1, st).copy()
    if d.get('boucle') and not d.get('mus'):  # la fin se fond dans le début : aucune couture
        x = int(min(2.5, len(a) / SR * .25) * SR); t = np.linspace(0, 1, x)[:, None]; b = a[:-x].copy(); b[:x] = a[:x] * np.sin(t * np.pi / 2) + a[-x:] * np.cos(t * np.pi / 2); a = b
    else: n = min(len(a), int((d.get('fo') or (2. if d.get('mus') else min(.25, len(a) / SR * .3))) * SR)); a[len(a) - n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; k = min(96, len(a)); a[:k] *= np.linspace(0, 1, k)[:, None]
    m = a.mean(1); w = int(.05 * SR); z = np.sqrt(np.convolve(m * m, np.ones(w) / w, 'same')) if len(m) > w else np.array([np.sqrt((m * m).mean())]); fort = np.percentile(z, 95) + 1e-9; cible = {True: .11, False: .2}[bool(d.get('boucle') or d.get('mus'))]; g = cible / fort; p = np.abs(a).max() * g
    a = a * g; return np.tanh(a * 1.05) / 1.05 if p > .95 else a
def fait(noms):
    ch = json.load(open(CHOIX)); T = json.load(open(R + '/res/sons.json')) if os.path.exists(R + '/res/sons.json') else {}; os.makedirs(R + '/res/son', exist_ok=True)
    for n in noms or ch:
        d = LISTE[n]; fs = []; 
        for i, c in enumerate(ch[n]):
            a = traite(brut(c), d, c); o = f'{n}{"_" + str(i + 1) if len(ch[n]) > 1 else ""}.ogg'; q = '96k' if d.get('mus') else '72k' if d.get('st') else '56k'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(a.shape[1]), '-i', '-', '-c:a', 'libopus', '-b:a', q, '-map_metadata', '-1', f'{R}/res/son/{o}'], input=a.astype('f4').tobytes(), check=True); fs.append(o)
        T[n] = {'f': fs[0] if len(fs) == 1 else fs, **({'boucle': 1} if d.get('boucle') else {}), **({'flux': 1} if d.get('mus') else {}), **{k: d[k] for k in ('v', 'r', 'var', 'portee', 'echo') if k in d}}; print(n, len(fs), flush=True)
    T = {n: T[n] for n in sorted(T) if n in ch}; json.dump(T, open(R + '/res/sons.json', 'w'), ensure_ascii=False, separators=(',', ':')); utiles = {f for t in T.values() for f in ([t['f']] if isinstance(t['f'], str) else t['f'])}
    for f in os.listdir(R + '/res/son'):
        if f not in utiles: os.remove(f'{R}/res/son/{f}')
    A = {}
    for n in ch:
        for c in ch[n]: A.setdefault((c['creator'] or 'anonyme', c['licence']), set()).add(re.sub(r'\.(wav|mp3|ogg|flac|aiff?)$', '', c['title'] or '?', flags=re.I))
    base = ['Univers : Kaatieverse, le RP et ses joueurs.', 'Inspiré de Fundamental Paper Education.', 'Moteur : three.js, three-mesh-bvh (licence MIT).', 'Capture de mouvement : Carnegie Mellon University (mocap.cs.cmu.edu).', 'Polices : Londrina Solid, Kalam (licence OFL).', 'Sons et musiques trouvés sur Openverse (openverse.org), raccourcis et retouchés pour le jeu :']
    open(R + '/js/credits.js', 'w').write('// Remplie par outils/sons.py : auteurs des sons et musiques libres.\nexport const CREDITS = ' + json.dumps(base + [f'{a} ({l}) : {", ".join(sorted(t))}' for (a, l), t in sorted(A.items(), key=lambda x: x[0][0].lower())], ensure_ascii=False, indent=1) + ';\n')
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
