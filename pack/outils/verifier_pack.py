#!/usr/bin/env python3
"""Vérifie que toutes les parties du pack ont été dézippées : lit MANIFESTE_DES_PARTIES.txt
et dit quelles parties manquent (un morceau de vidéo déjà recollé compte comme présent)."""
import os, re, sys
from collections import defaultdict

racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
manifeste = os.path.join(racine, 'MANIFESTE_DES_PARTIES.txt')
if not os.path.exists(manifeste):
    sys.exit("MANIFESTE_DES_PARTIES.txt introuvable : la partie 01 n'est pas dézippée ici.")

total = None
attendu = defaultdict(list)
for ligne in open(manifeste, encoding='utf-8'):
    m = re.match(r'#\s*TOTAL_PARTIES\s*=\s*(\d+)', ligne)
    if m:
        total = int(m.group(1))
    if not ligne.strip() or ligne.startswith('#'):
        continue
    champs = ligne.rstrip('\n').split('\t')
    attendu[int(champs[0])].append((champs[2], int(champs[1])))

manque = defaultdict(list)
for partie, fichiers in sorted(attendu.items()):
    for chemin, taille in fichiers:
        p = os.path.join(racine, chemin)
        if os.path.exists(p) and os.path.getsize(p) == taille:
            continue
        recolle = re.sub(r'\.morceau\d+sur\d+\.mp4$', '.mp4', p)
        if recolle != p and os.path.exists(recolle):
            continue
        manque[partie].append(chemin + (' (taille différente)' if os.path.exists(p) else ''))

if not manque:
    print(f"Tout est là : les {total or len(attendu)} parties sont dézippées.")
    if any('.morceau' in c and os.path.exists(os.path.join(racine, c)) for f in attendu.values() for c, _ in f):
        print("Pense à lancer « bash outils/recoller_videos.sh » si ce n'est pas déjà fait.")
else:
    print('Parties manquantes ou incomplètes : ' + ', '.join(f'{p:02d}' for p in sorted(manque)))
    for p in sorted(manque):
        print(f'  partie {p:02d} :')
        for c in manque[p]:
            print(f'    - {c}')
    print("Demande à l'utilisateur de renvoyer ces parties (Pack-Remake-Grand-Raid-partie-XX-sur-16.zip).")
