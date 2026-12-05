#!/usr/bin/env python3
"""Découpe story/film2/script.md en battements par scène -> story/film2/scenes/sNN.json
Chaque battement : {"i": n, "t": "dir", "x": texte}  (didascalie)
               ou {"i": n, "t": "rep", "qui": nom, "mode": ""|"narration"|..., "x": texte}  (réplique, MOT POUR MOT)
Les scènes de film ne retapent jamais les répliques : elles les appellent par leur numéro."""
import re, json, os, sys, collections
RAC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(RAC, 'story/film2/script.md'), encoding='utf-8').read().split('\n')
REP = re.compile(r'^([A-ZÉÈÀÂÎÔÛ][\wéèêëàâîïôöûüç\'’ .\-]{0,40}?)(?:,\s*([^:]{1,40}?))?\s:\s(.+)$')
scenes, cur, acte = [], None, ''
for ln in src:
    s = ln.strip()
    if not s or s.startswith('<!--') or s.startswith('|'):
        continue
    m = re.match(r'^###\s*Scène\s+(\d+)\s*:\s*(.+)$', s)
    if m:
        cur = {'n': int(m.group(1)), 'titre': m.group(2).strip(), 'acte': acte, 'b': []}
        scenes.append(cur); continue
    m = re.match(r'^###\s*(Scène post-générique.*)$', s)
    if m:
        cur = {'n': 41, 'titre': 'Scène post-générique', 'acte': acte, 'b': []}
        scenes.append(cur); continue
    m = re.match(r'^###\s*(ACTE .+)$', s)
    if m:
        acte = m.group(1).strip(); cur = None; continue
    if cur is None:
        continue
    if s.startswith('###'):
        cur['b'].append({'t': 'titre', 'x': s.lstrip('# ').strip()}); continue
    m = REP.match(s)
    if m and len(m.group(1).split()) <= 5:
        cur['b'].append({'t': 'rep', 'qui': m.group(1).strip(), 'mode': (m.group(2) or '').strip(), 'x': m.group(3).strip()})
    else:
        cur['b'].append({'t': 'dir', 'x': s})
out = os.path.join(RAC, 'story/film2/scenes'); os.makedirs(out, exist_ok=True)
qui = collections.Counter(); tot = 0
for sc in scenes:
    for i, b in enumerate(sc['b']):
        b['i'] = i
    json.dump(sc, open(os.path.join(out, 's%02d.json' % sc['n']), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    reps = [b for b in sc['b'] if b['t'] == 'rep']
    for b in reps: qui[b['qui'] + ('|' + b['mode'] if b['mode'] else '')] += 1
    d = sum(max(1.3, 0.82 + 0.041 * len(b['x'])) * 1.3 + 0.5 for b in reps)
    tot += d
    print('s%02d %-38s rep=%3d dir=%3d  dialogue≈%4.0fs  [%s]' % (sc['n'], sc['titre'][:38], len(reps), len(sc['b']) - len(reps), d, sc['acte'][:10]))
print('TOTAL dialogue ≈ %.1f min' % (tot / 60))
print(sorted(qui.items(), key=lambda kv: -kv[1]))
