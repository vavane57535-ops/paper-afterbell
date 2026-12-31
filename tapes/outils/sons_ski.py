"""Sons de la cassette 03 : repris de Paper Requiem (déjà libres et crédités), avec leurs auteurs. Fabrique : python tapes/outils/sons_ski.py"""
import json, os, re, shutil, subprocess
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); Q = os.path.join(R, '..', 'requiem')
NOMS = 'pas_neige hurle_loin hurle gronde flaire piege pieges fusil fusil_arme glace_craque glace_casse pioche_vol pioche neige_vent tempete papier_vole feu grotte bourrasque siffle course_loup saut_loup morsure neige encre jet mus_grotte mus_chalet porte_bus plume_ecrit laser_vise'.split()
src = json.load(open(Q + '/res/sons.json')); src = src.get('sons', src); T = json.load(open(R + '/res/sons.json')); choix = json.load(open(Q + '/outils/sons_choix.json')); A = {}
def auteurs(x):
    if isinstance(x, dict):
        if 'creator' in x and 'title' in x:
            via = x.get('via') or ('kenney.nl' if x['creator'] == 'Kenney' else 'opengameart.org' if 'opengameart' in x.get('page', '') else 'freesound.org, recueil ESC-50' if 'freesound' in x.get('page', '') else re.sub(r'https?://(www\.)?|/.*', '', x.get('page', '')))
            via = 'freesound.org, recueil ESC-50' if 'esc' in via.lower() and 'freesound' not in via else via; A.setdefault(f"{x['creator']} ({x.get('licence', 'CC0')}, {via})", set()).add((x.get('lot') if x['creator'] in ('Kenney', 'rubberduck', 'artisticdude') else x['title']) or x['title'])
        [auteurs(v) for v in x.values()]
    elif isinstance(x, list): [auteurs(v) for v in x]
for n in NOMS:
    e = src[n]; L = e['f'] if isinstance(e['f'], list) else [e['f']]
    if n in T and not T[n].get('ski'): raise SystemExit('nom déjà pris : ' + n)
    for f in L: shutil.copy(f'{Q}/res/son/{f}', f'{R}/res/son/{f}')
    d = float(subprocess.check_output(['ffprobe', '-v', '0', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{R}/res/son/{L[0]}'])); o = {'f': e['f'], 'd': round(d, 2), 'v': e.get('v', 1), 'ski': 1}
    for k in ('var', 'echo', 'r'):
        if k in e: o[k] = e[k]
    if e.get('boucle') or n.startswith('mus_') or n == 'pieges': o['boucle'] = 1
    T[n] = o; auteurs(choix.get(n))
json.dump(T, open(R + '/res/sons.json', 'w'), ensure_ascii=False, separators=(',', ':'))
c = open(R + '/js/credits.js').read(); i = c.index('['); C = json.loads(re.sub(r',\s*\]', ']', c[i:c.rindex(']') + 1]))
for a, S in sorted(A.items()):
    k = next((j for j, l in enumerate(C) if l.lower().startswith(a.lower() + ' :')), None)
    if k is None: C.append(f"{a} : {', '.join(sorted(S))}")
    else: M = [s for s in sorted(S) if s.strip().lower() not in C[k].lower()]; C[k] += ''.join(', ' + s for s in M)
C = C[:6] + sorted(C[6:], key=str.lower); open(R + '/js/credits.js', 'w').write('// Remplie par outils/sons.py et outils/sons_ski.py.\nexport const CREDITS = ' + json.dumps(C, ensure_ascii=False, indent=1) + ';\n'); print(len(NOMS), 'sons', len(A), 'auteurs')
