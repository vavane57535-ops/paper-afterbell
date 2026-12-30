"""Fabrique res/son/*.ogg, res/sons.json et js/credits.js d'après outils/sons_liste.py.
python outils/sons.py [nom…] · python outils/sons.py --credits · --menage : retire aussi de res/son ce qui n'est plus dans la liste (jamais sans le demander).
SONS_LOCAL : dossier qui contient les recueils legerdo/open-game-sfx-index, karolpiczak/esc-50 et 0lhi/freepd (leurs fichiers bruts ne sont pas dans le dépôt)."""
import json, os, re, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(ICI); sys.path.insert(0, ICI)
import numpy as np
import sons_base as B
from sons_base import SR, traite, lis, force, ff
from sons_liste import S
J = R + '/res/sons.json'
def autre(c):  # la même recette pour l'autre oreille : synthèses et tapis tirés autrement, événements un peu plus près ou plus loin
    if c.get('couches'): return {**c, 'couches': [autre(k) for k in c['couches']]}
    c = dict(c)
    if c.get('synthese'): c['graine'] = c.get('graine', 0) + 57
    if c.get('tapis'): c['tapis'] += 1
    if c.get('t') and not c.get('fixe'): c['g'] = c.get('g', 0) + (3 if round(c['t'] * 10) % 2 else -4)
    return c
def deux(c, d):  # une matière large : deux tirages presque indépendants, un peu mêlés pour garder un centre
    a, b = B.couche(c, d, 1), B.couche(autre(c), d, 1); n = min(len(a), len(b)); a, b = a[:n], b[:n]; a = a / force(a); b = b / force(b); return np.concatenate([a + .35 * b, b + .35 * a], 1) * .15
def fini(a, d, c):  # niveau, puis crêtes retenues ; plein : l'attaque monte à -1 dB, le corps suit
    boucle = d.get('boucle'); g = (.11 if boucle else .2) / force(a) * 10 ** (c.get('gf', d.get('gf', 0)) / 20)
    if d.get('plein'): g = max(g, .89 / (np.abs(a).max() + 1e-9))
    return B.limite(a * min(g, 2 * .89 / (np.abs(a).max() + 1e-9)))
def prepare(c, d):
    st = 2 if d.get('st') or d.get('mus') else 1
    if d.get('mus') and d.get('boucle'):  # musique : coupée sur la mesure ; la fin se fond dans ce qui précédait le premier temps, qui reste net
        x = .3; k = c['couches'][0] if c.get('couches') else c; a = lis(os.path.join(B.LOCAL, k['local']), 2)[int((k['de'] - x) * SR):int(k['a'] * SR)]; n = int(x * SR); t = np.linspace(0, np.pi / 2, n)[:, None]; a[-n:] = a[-n:] * np.cos(t) ** 2 + a[:n] * np.sin(t) ** 2; a = ff(a[n:], [f"highpass=f={d.get('hp') or 28}"]); return fini(a, d, c)
    if d.get('tour'):  # boucle faite d'événements : ce qui déborde du tour retombe au début, aucun fondu
        a = deux(c, d) if d.get('large') else B.couche(c, d, st); n = int(d['tour'] * SR); a = ff(np.concatenate([a, a[:n]]), [f"highpass=f={d.get('hp') or 32}"])[:len(a)]; o = np.zeros((n, a.shape[1]), 'f4')
        for i in range(0, len(a), n): o[:len(a[i:i + n])] += a[i:i + n]
        e = np.convolve(np.concatenate([o, o[:960]]).mean(1) ** 2, np.ones(960), 'valid')[:n]; i = (int(e.argmin()) + 480) % n; return fini(o if d.get('fixe') else np.roll(o, -i, 0), d, c)
    v = B.couche, B.force
    try:
        if d.get('large'): a_ = deux(c, d); B.couche = lambda *_: a_
        a = traite(c, d)
    finally: B.couche, B.force = v
    if d.get('plein') or d.get('gf'): a = fini(a, d, c)
    if d.get('serre') and not d.get('boucle') and not d.get('mus'):  # la fin qu'on n'entend plus ne fait pas attendre
        e = np.abs(a).max(1); n = min(len(a), int(np.nonzero(e > e.max() * .003)[0][-1] + .04 * SR)); k = min(n, int(.04 * SR)); a = a[:n].copy(); a[n - k:] *= np.linspace(1, 0, k)[:, None]
    return a
def choc(a, q):  # l'instant où le coup tombe vraiment, une fois l'élan rogné
    e = np.abs(a).max(1); i = max(0, int((q - .3) * SR)); w = e[i:int((q + .06) * SR)]; return round((i + int(np.argmax(w > .8 * w.max()))) / SR, 2)
def un(n):
    C, d = S[n]; fs = []; du = 0; pics = []
    for i, c in enumerate(C):
        a = prepare(c, d); st = a.shape[1]; pics += [choc(a, d['pic'])] if d.get('pic') else []; o = f'{n}{"_" + str(i + 1) if len(C) > 1 else ""}.ogg'
        for _ in range(3):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(st), '-i', '-', '-c:a', 'libopus', '-b:a', f"{d.get('kb') or (72 if st == 2 else 48)}k", '-map_metadata', '-1', '-fflags', '+bitexact', f'{R}/res/son/{o}'], input=a.astype('f4').tobytes(), check=True); pk = np.abs(lis(f'{R}/res/son/{o}', st)).max()
            if pk <= .955: break
            a = a * (.94 / pk)
        fs.append(o); du = max(du, len(a) / SR)
    return n, {'f': fs[0] if len(fs) == 1 else fs, 'd': round(du, 2), **{k: d[k] for k in ('boucle', 'v', 'var', 'echo') if k in d}, **({'pic': pics[0] if len(pics) == 1 else pics} if pics else {})}
def feuilles(c): return [f for k in c['couches'] for f in feuilles(k)] if c.get('couches') else [c]
def credits():
    A = {}
    for C, d in S.values():
        for c in C:
            for f in feuilles(c):
                if f.get('licence'): A.setdefault((f['creator'], f['licence'], f.get('via') or ''), set()).add(re.sub(r'\.(wav|mp3|ogg|flac|aiff?)$', '', f.get('lot') or f['title'], flags=re.I))
    base = ['Univers et personnages : Kaatieverse, le RP et ses joueurs.', 'Moteur : three.js (licence MIT).', 'Capture de mouvement : Carnegie Mellon University (mocap.cs.cmu.edu).', 'Polices : Kalam, Barlow Condensed (licence OFL).', 'Voix : des bips calculés par le jeu, réglés sur le physique de chacun. Aucun enregistrement de voix, personne n’est imité.', 'Bruitages et musiques libres, coupés, mélangés et retouchés pour le jeu ; le reste est fabriqué par synthèse. Licences : creativecommons.org (CC0 1.0, CC BY 3.0).']
    L = [f'{a} ({l}{", " + w if w else ""}) : {", ".join(sorted(t))}' for (a, l, w), t in sorted(A.items(), key=lambda x: x[0][0].lower())]
    open(R + '/js/credits.js', 'w').write('// Remplie par outils/sons.py.\nexport const CREDITS = ' + json.dumps(base + L, ensure_ascii=False, indent=1) + ';\n')
def ecrit(T): f = J + '.t'; json.dump(dict(sorted(T.items())), open(f, 'w'), ensure_ascii=False, separators=(',', ':')); os.replace(f, J)
if __name__ == '__main__':
    from multiprocessing import Pool
    A = sys.argv[1:]; noms = [a for a in A if a[0] != '-']; T = json.load(open(J)) if os.path.exists(J) else {}; T = {k: v for k, v in T.items() if k in S or '--menage' not in A}
    if '--credits' not in A:
        with Pool(int(os.environ.get('SONS_PROC') or 4)) as p:
            for n, t in p.imap_unordered(un, noms or list(S)): T[n] = t; print(n, t['d'], end=' · ', flush=True)
        ecrit(T)
    if '--menage' in A:
        utiles = {f for t in T.values() for f in ([t['f']] if isinstance(t['f'], str) else t['f'])}
        for f in os.listdir(R + '/res/son'):
            if f not in utiles: os.remove(f'{R}/res/son/{f}'); print('retiré', f)
    credits(); print('\n', len(T), 'sons')
