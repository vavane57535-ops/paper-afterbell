"""Fabrique res/son/*.ogg, res/sons.json et js/credits.js d'après outils/sons_liste.py.
python outils/sons.py [nom…] · SONS_LOCAL : dossier qui contient les recueils legerdo/open-game-sfx-index et karolpiczak/esc-50 (leurs fichiers bruts ne sont pas dans le dépôt)."""
import json, os, re, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(ICI); sys.path.insert(0, ICI)
import numpy as np
from sons_base import SR, traite, lis
from sons_liste import S
J = R + '/res/sons.json'
def un(n):
    C, d = S[n]; fs = []; du = 0
    for i, c in enumerate(C):
        a = traite(c, d); o = f'{n}{"_" + str(i + 1) if len(C) > 1 else ""}.ogg'
        for _ in range(3):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libopus', '-b:a', '48k', '-map_metadata', '-1', '-fflags', '+bitexact', f'{R}/res/son/{o}'], input=a.astype('f4').tobytes(), check=True); pk = np.abs(lis(f'{R}/res/son/{o}')).max()
            if pk <= .955: break
            a = a * (.94 / pk)
        fs.append(o); du = max(du, len(a) / SR)
    return n, {'f': fs[0] if len(fs) == 1 else fs, 'd': round(du, 2), **{k: d[k] for k in ('boucle', 'v', 'var', 'echo') if k in d}}
def feuilles(c): return [f for k in c['couches'] for f in feuilles(k)] if c.get('couches') else [c]
def credits():
    A = {}
    for C, d in S.values():
        for c in C:
            for f in feuilles(c):
                if f.get('licence'): A.setdefault((f['creator'], f['licence'], f.get('via') or ''), set()).add(re.sub(r'\.(wav|mp3|ogg|flac|aiff?)$', '', f.get('lot') or f['title'], flags=re.I))
    base = ['Univers et personnages : Kaatieverse, le RP et ses joueurs.', 'Moteur : three.js (licence MIT).', 'Capture de mouvement : Carnegie Mellon University (mocap.cs.cmu.edu).', 'Polices : Kalam, Barlow Condensed (licence OFL).', 'Voix de synthèse : modèles Larynx (licence MIT), d’après les corpus M-AILABS / LibriVox et SIWIS (CC BY 4.0). Aucune personne n’est imitée.', 'Bruitages libres, coupés, mélangés et retouchés pour le jeu ; le reste est fabriqué par synthèse. Licences : creativecommons.org (CC0 1.0, CC BY 3.0).']
    L = [f'{a} ({l}{", " + w if w else ""}) : {", ".join(sorted(t))}' for (a, l, w), t in sorted(A.items(), key=lambda x: x[0][0].lower())]
    open(R + '/js/credits.js', 'w').write('// Remplie par outils/sons.py.\nexport const CREDITS = ' + json.dumps(base + L, ensure_ascii=False, indent=1) + ';\n')
if __name__ == '__main__':
    from multiprocessing import Pool
    T = json.load(open(J)) if os.path.exists(J) else {}; T = {k: v for k, v in T.items() if k.startswith('v_') or k in S}
    with Pool(int(os.environ.get('SONS_PROC') or 4)) as p:
        for n, t in p.imap_unordered(un, sys.argv[1:] or list(S)): T[n] = t; print(n, t['d'], end=' · ', flush=True)
    json.dump(dict(sorted(T.items())), open(J, 'w'), ensure_ascii=False, separators=(',', ':')); utiles = {f for t in T.values() for f in ([t['f']] if isinstance(t['f'], str) else t['f'])}
    for f in os.listdir(R + '/res/son'):
        if f not in utiles: os.remove(f'{R}/res/son/{f}')
    credits(); print('\n', len(T), 'sons')
