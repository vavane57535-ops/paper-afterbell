# Build the film's base project (all characters with named animations) from the sprite catalogs, through the
# SpriteRush API, then write base30.srush + base30_info.json (anim metadata, heights, voices, subtitle colours).
import json, os, sys, colorsys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from sr import api
FILM = '/home/claude/work/film30'
SH = FILM + '/sheets'
CAST = [  # film name, catalog key, sheet image
    ('Evan', 'sonic_sa3', SH + '/sonic_sa3.png'),
    ('Ink', 'silver', SH + '/silver.png'),
    ('Ashura', 'shadow', SH + '/shadow.png'),
    ('Luna', 'blaze', SH + '/blaze.png'),
    ('Erzo', 'knuckles', '/home/claude/work/fight2/kn3.png'),
    ('Hanane', 'surge', SH + '/surge_t.png'),
    ('Sasaki', 'tails', SH + '/tails.png'),
    ('Darky', 'eggman', SH + '/eggman.png'),
    ('Metallix', 'metallix', SH + '/metallix.png'),
]
ONLY = sys.argv[1:] or None
SUBCOL = {  # subtitle fill / outline (measured on his videos when the character appears there)
    'Evan': ('#003ce4', '#000000'), 'Ashura': ('#f01818', '#000000'), 'Erzo': ('#f01800', '#000000'),
    'Hanane': ('#00a800', '#000000'), 'Luna': ('#e2b4f2', '#783054'), 'Darky': ('#e41818', '#fcd800'),
    'Sasaki': ('#ffb400', '#000000'), 'Ink': ('#d6f6ff', '#0a4a5a'), 'Metallix': ('#ffffff', '#c00018'),
    'Raven': ('#788490', '#d8d8d8'), 'Kevin': ('#36c25a', '#000000'), 'Ines': ('#ff7ac8', '#000000'), 'Lucas': ('#a46cff', '#000000'),
    'Tous': ('#ffffff', '#000000'), 'Bot': ('#5865f2', '#ffffff'),
}
ROLE = {'Evan': 'proprio', 'Ink': 'fondateur', 'Ashura': 'staff', 'Luna': 'staff', 'Erzo': 'membre', 'Hanane': 'membre',
        'Sasaki': 'membre', 'Darky': 'membre', 'Metallix': 'hacker'}
VOICES = {'Evan': ['evan_1', 'evan_2'], 'Ink': ['ink_1'], 'Ashura': ['ashura_1'], 'Luna': ['luna_1'], 'Erzo': ['erzo_1'],
          'Hanane': ['hanane_1'], 'Darky': ['darky_1', 'darky_2', 'darky_3'], 'Raven': ['raven_1'],
          'Sasaki': ['kid_alt_hey_01', 'kid_alt_question_01', 'kid_alt_oh_01', 'kid_alt_excl_01', 'kid_alt_hey_02', 'kid_alt_question_02'],
          'Metallix': ['robot_voice_01', 'robot_blip_02', 'robot_data_chirp_01', 'robot_voice_02'],
          'Kevin': ['male_blip_01', 'male_huh_01'], 'Lucas': ['male_blip_02', 'male_hm_01'], 'Ines': ['female_hey_01', 'female_oh_01'], 'Bot': ['robot_blip_notif']}
# NPC members: recoloured copies of a few characters (only some anims)
NPCS = [('Kevin', 'sonic_sa3', 'Evan', (0.33, None)), ('Ines', 'tails', 'Sasaki', (0.90, None)), ('Lucas', 'knuckles', 'Erzo', (0.76, None)),
        ('Raven', 'metallix', 'Metallix', (None, 0.25))]
NPC_ANIMS = ['idle', 'walk', 'run', 'surprised', 'shocked', 'hurt', 'down', 'sad', 'angry', 'point', 'laugh', 'talk', 'scared', 'cross_arms', 'look_up', 'wave', 'victory', 'thumbs_up']

def recolor(src, dst, hue, sat):
    """hue: new hue for the saturated main colour family; sat: multiply saturation (greying)"""
    im = Image.open(src).convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255
    rgb = a[..., :3]; al = a[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1); s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    out = np.asarray(im).copy()
    hsv = np.zeros_like(rgb)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    d = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    # main family = the most common saturated hue (by 30° bins)
    m = (al > 0.5) & (s > 0.45) & (mx > 0.25)
    hist = np.bincount((h[m] * 12).astype(int) % 12, minlength=12)
    main = hist.argmax()
    fam = m & (np.abs(((h * 12) - main - 0.5 + 6) % 12 - 6) < 1.3)
    nh = h.copy(); ns = s.copy(); v = mx
    if hue is not None: nh = np.where(fam, hue, h)
    if sat is not None: ns = np.where(al > 0.5, s * sat, s)
    import numpy as _np
    c = v * ns; x = c * (1 - _np.abs((nh * 6) % 2 - 1)); mm = v - c
    k = (nh * 6).astype(int) % 6
    R = _np.choose(k, [c, x, 0 * c, 0 * c, x, c]) + mm
    Gc = _np.choose(k, [x, c, c, x, 0 * c, 0 * c]) + mm
    B = _np.choose(k, [0 * c, 0 * c, x, c, c, x]) + mm
    sel = fam if sat is None else (al > 0.5)
    out[..., 0] = np.where(sel, (R * 255).round(), out[..., 0])
    out[..., 1] = np.where(sel, (Gc * 255).round(), out[..., 1])
    out[..., 2] = np.where(sel, (B * 255).round(), out[..., 2])
    Image.fromarray(out.astype(np.uint8)).save(dst)

def load_cat(key):
    c = json.load(open(f'{SH}/{key}_anims.json'))
    an = json.load(open(f'{SH}/{key}_an.json'))
    return c, an

def groups_for(char, cat, an, names=None):
    G = []
    for a in cat['anims']:
        if names and a['name'] not in names: continue
        ids = []
        for g, k in a['frames']:
            ids.append(an['groups'][g]['sprites'][k])
        G.append({'name': f"{char} {a['name']}", 'sprites': ids})
    return G

def import_char(char, key, sheet, cat, an, names=None):
    opts = cat.get('analyze_options') or {}
    grp = groups_for(char, cat, an, names)
    api({'cmd': 'sheet.import', 'args': {'path': sheet, 'name': char, 'options': opts, 'groups': grp, 'fps': 12, 'align': 'auto'}})
    faces_left = cat.get('faces', 'R') == 'L'
    C = []
    if faces_left: C.append({'cmd': 'char.update', 'args': {'char': char, 'facesLeft': True}})
    for a in cat['anims']:
        if names and a['name'] not in names: continue
        n = f"{char} {a['name']}"
        C.append({'cmd': 'anim.update', 'args': {'char': char, 'anim': n, 'fps': a.get('fps', 12), 'loop': a.get('loop', 'once')}})
        nm = a['name']
        if nm.startswith('spin') or 'ball' in a.get('desc', '').lower(): C.append({'cmd': 'anim.align', 'args': {'char': char, 'anim': n, 'mode': 'center'}})
        if a.get('faces', cat.get('faces', 'R')) != cat.get('faces', 'R'):
            C.append({'cmd': 'anim.transform', 'args': {'char': char, 'anim': n, 'op': 'flipX'}})
    api(C)

def main():
    api({'cmd': 'project.new', 'args': {'name': 'Le Grand Raid — base', 'seconds': 10}})
    info = {'chars': {}, 'npc': {}, 'subcol': SUBCOL, 'role': ROLE, 'loop_ok': ['run', 'run_fast', 'walk', 'spin', 'fly', 'hover', 'spin_dash', 'combo']}
    for char, key, sheet in CAST:
        if ONLY and char not in ONLY: continue
        if not os.path.exists(f'{SH}/{key}_anims.json'):
            print('skip (no catalog yet):', char); continue
        cat, an = load_cat(key)
        import_char(char, key, sheet, cat, an)
        meta = {}
        for a in cat['anims']:
            meta[a['name']] = {'loop': a.get('loop', 'once'), 'seamless': bool(a.get('seamless')), 'n': len(a['frames']),
                               'contact': a.get('contact'), 'rest': 0, 'desc': a.get('desc', ''), 'fps': a.get('fps', 12)}
        idle = next((a for a in cat['anims'] if a['name'] == 'idle'), cat['anims'][0])
        g, k = idle['frames'][0]
        hgt = an['sprites'][an['groups'][g]['sprites'][k]]['h']
        info['chars'][char] = {'key': key, 'anims': meta, 'height': hgt, 'voices': VOICES.get(char, []), 'role': ROLE.get(char),
                               'faces': cat.get('faces', 'R'), 'notes': cat.get('notes', '')}
        print(char, len(cat['anims']), 'anims, height', hgt)
    for npc, key, src, (hue, sat) in NPCS:
        if ONLY and npc not in ONLY: continue
        if not os.path.exists(f'{SH}/{key}_anims.json') or src not in info['chars']: continue
        cat, an = load_cat(key)
        sheet = dict((k, s) for _, k, s in CAST)[key]
        dst = f'{SH}/npc_{npc}.png'
        recolor(sheet, dst, hue, sat)
        names = [a['name'] for a in cat['anims'] if a['name'] in NPC_ANIMS]
        import_char(npc, key, dst, cat, an, names)
        meta = {n: info['chars'][src]['anims'][n] for n in names}
        info['chars'][npc] = dict(info['chars'][src], anims=meta, voices=VOICES.get(npc, []), role='membre')
        print('npc', npc, len(names))
    api({'cmd': 'project.save', 'args': {'path': FILM + '/base30.srush'}})
    json.dump(info, open(FILM + '/base30_info.json', 'w'), ensure_ascii=False, indent=1)
    print('saved', os.path.getsize(FILM + '/base30.srush') // 1024, 'KB')


# ---------------- props: small pictures used as actors (TV screen states, signs, debris...) ----------------
def build_props_sheet(items, out):
    """items: [(anim name, [png paths])] -> one sheet (a row per anim) + groups by matching the placed boxes"""
    rows, W, H = [], 0, 4
    for name, paths in items:
        ims = [Image.open(p).convert('RGBA') for p in paths]
        rows.append((name, ims, H))
        W = max(W, sum(im.width + 8 for im in ims) + 8)
        H += max(im.height for im in ims) + 10
    sheet = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    boxes = []
    for name, ims, y in rows:
        x = 4
        for im in ims:
            sheet.alpha_composite(im, (x, y))
            bb = im.getbbox() or (0, 0, im.width, im.height)
            boxes.append((name, x + bb[0], y + bb[1]))
            x += im.width + 8
    sheet.save(out)
    return boxes

def import_props(items, char='Props'):
    out = SH + '/props_sheet.png'
    boxes = build_props_sheet(items, out)
    an = api({'cmd': 'sheet.analyze', 'args': {'path': out, 'options': {'ignoreText': False, 'gap': 0}}})
    groups = {}
    for name, x, y in boxes:
        hit = [s['i'] for s in an['sprites'] if abs(s['x'] - x) <= 1 and abs(s['y'] - y) <= 1]
        if len(hit) != 1: raise RuntimeError(f'prop {name} at {x},{y}: {hit}')
        groups.setdefault(name, []).append(hit[0])
    api({'cmd': 'sheet.import', 'args': {'path': out, 'name': char, 'options': {'ignoreText': False, 'gap': 0},
                                         'groups': [{'name': f'{char} {n}', 'sprites': ids} for n, ids in groups.items()], 'fps': 8, 'align': 'feet'}})
    return list(groups)

if __name__ == '__main__':
    main()
