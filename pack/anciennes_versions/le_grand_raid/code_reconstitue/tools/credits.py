# Credits pages (ASS text) for the music and sounds actually used in the scenes, plus the sprite credits.
import json, glob, os
FILM = '/home/claude/work/film30'
cat = json.load(open(FILM + '/audio/catalog.json'))
byfile = {}
for e in cat:
    byfile[os.path.abspath(os.path.join(FILM, 'audio', e['file']))] = e
used = set()
ORDER = ['s00_open', 's01_title', 's02_general', 's05_metallix', 's07_escape', 's07b_lair', 's08_archive', 's10b_walk', 's11_cour',
         's12b_corbeille', 's13b_delete', 's14_ruines', 's15_corbeille', 's16_toit', 's17b_apres', 's18_epilogue', 's19_stinger']
for p in [f'{FILM}/scenes/{n}.json' for n in ORDER]:
    m = json.load(open(p))
    for e in m.get('mix', []): used.add(os.path.abspath(e['file']))
    for e in m.get('music', []): used.add(os.path.abspath(e['file']))
music, sfx, sfx_free = [], {}, set()
for f in sorted(used):
    e = byfile.get(f)
    if not e: continue
    lic = e.get('license') or ''
    if e['kind'] == 'music':
        music.append(f"« {e.get('title')} » — {e.get('author')} ({lic.split('(')[0].strip()})")
    elif 'CC0' in lic:
        sfx_free.add((e.get('author') or '?').split(' (')[0].strip())
    else:
        sfx.setdefault(e.get('author') or '?', lic.split('(')[0].strip())
pages = []
pages.append("LE GRAND RAID\\Nun film du serveur\\N\\NÉcrit, animé et monté avec SpriteRush")
pages.append("Evan — Ink — Ashura — Luna\\NErzo — Hanane — Sasaki — Darky\\N\\Net Metallix\\N\\N(et Raven, toujours Metal Sonic)")
for i in range(0, len(music), 6):
    pages.append('MUSIQUES\\N' + '\\N'.join(music[i:i + 6]))
pages.append("Musiques de Kevin MacLeod (incompetech.com)\\Nsous licence Creative Commons BY 4.0\\N\\NMusic by Eric Matyas, www.soundimage.org")
items = [f'{a} ({l})' for a, l in sorted(sfx.items())]
for i in range(0, len(items), 7):
    pages.append('BRUITAGES (avec crédit)\\N' + '\\N'.join(items[i:i + 7]))
fr = sorted(sfx_free)
for i in range(0, len(fr), 9):
    pages.append('BRUITAGES (CC0, merci !)\\N' + ', '.join(fr[i:i + 9]))
pages.append("Voix : les vrais bruits des persos\\Ndes vidéos du serveur\\N\\NPolices : Montserrat, Share Tech Mono, Bangers (OFL)")
pages.append("SPRITES : SEGA / Sonic Team\\Net les artistes crédités sur les planches :\\NManiaMadnez, guerreroend, Gabriel Frag, 2chao2,\\NFox Omega, Toadkarter, Zach « Zin » Furr, Cylent Nite,\\NDolphman, Metamask, Tonberry2k, NinjaRaccoon,\\NGardow, Sk8trHog, Solink, Dr. Helix, OmegaSonic0")
pages.append("Décors : l'école en papier du serveur\\N\\NMerci d'avoir regardé !\\Net cliquez pas sur les liens nitro.")
os.makedirs(FILM + '/out', exist_ok=True)
json.dump(pages, open(FILM + '/out/credits_pages.json', 'w'), ensure_ascii=False, indent=1)
print(len(pages), 'pages;', len(music), 'music;', len(sfx), 'credited sfx authors;', len(fr), 'cc0 authors')
