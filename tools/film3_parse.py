#!/usr/bin/env python3
"""Découpe story/film3/script.txt en battements par scène -> story/film3/scenes/sNN.json (même schéma que le film 2).
Battement : {"i": n, "t": "dir", "x": texte}                          didascalie
            {"i": n, "t": "rep", "qui": nom, "mode": "", "x": texte}   réplique, MOT POUR MOT
            [ÉCRAN] / [SON] -> t "rep" avec qui = "ÉCRAN" / "SON" (texte d'interface : film2.est_ui, F.carte)
Niveau scène : n, titre, acte, lieu, minutage, b."""
import re, json, os, collections
RAC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(RAC, 'story/film3/script.txt'), encoding='utf-8').read().split('\n')
RE_SC = re.compile(r'^SCÈNE\s+(\d+)\s+/\s+(.+)$')
RE_ACTE = re.compile(r'^(ACTE\s+[IVX]+\s+/\s+.+)$')
RE_LIEU = re.compile(r'^(?:INT|EXT)[. /].*·')
RE_MIN = re.compile(r'^(\d\d:\d\d)\s+à\s+(\d\d:\d\d)$')
RE_UI = re.compile(r'^\[(ÉCRAN|SON)\]\s*(.+)$')
RE_REP = re.compile(r'^([A-ZÉÈÀ][^—()\[\]]{0,40}?)(?:\s*\(([^)]{1,60})\))?\s+—\s+(.+)$')
scenes, cur, acte, depart = [], None, '', False
for ln in src:
    s = ln.strip()
    if not s: continue
    if not depart:
        if RE_ACTE.match(s): depart = True          # le découpage de tête commence par des minutages, jamais par « ACTE »
        else: continue
    m = RE_ACTE.match(s)
    if m:
        acte = re.sub(r'\s+/\s+', ' / ', m.group(1)); cur = None; continue
    m = RE_SC.match(s)
    if m:
        cur = {'n': int(m.group(1)), 'titre': m.group(2).strip(), 'acte': acte, 'lieu': '', 'minutage': '', 'b': []}
        scenes.append(cur); continue
    if cur is None: continue
    if not cur['lieu'] and RE_LIEU.match(s): cur['lieu'] = s; continue
    m = RE_MIN.match(s)
    if m and not cur['minutage']: cur['minutage'] = f'{m.group(1)} à {m.group(2)}'; continue
    m = RE_UI.match(s)
    if m: cur['b'].append({'t': 'rep', 'qui': m.group(1), 'mode': '', 'x': m.group(2).strip()}); continue
    m = RE_REP.match(s)
    if m and len(m.group(1).split()) <= 4:
        cur['b'].append({'t': 'rep', 'qui': m.group(1).strip(), 'mode': (m.group(2) or '').strip(), 'x': m.group(3).strip()})
    else:
        cur['b'].append({'t': 'dir', 'x': s})
out = os.path.join(RAC, 'story/film3/scenes'); os.makedirs(out, exist_ok=True)
qui = collections.Counter()
for sc in scenes:
    for i, b in enumerate(sc['b']): b['i'] = i
    json.dump(sc, open(os.path.join(out, 's%02d.json' % sc['n']), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    reps = [b for b in sc['b'] if b['t'] == 'rep']
    for b in reps: qui[b['qui'] + ('|' + b['mode'] if b['mode'] else '')] += 1
    print('s%02d %-34s rep=%3d dir=%3d  %-14s %s' % (sc['n'], sc['titre'][:34], len(reps), len(sc['b']) - len(reps), sc['minutage'], sc['acte'][:8]))
print(len(scenes), 'scènes')
print(sorted(qui.items(), key=lambda kv: -kv[1]))
