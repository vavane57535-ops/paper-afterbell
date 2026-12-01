# Shared staging for the scene scripts: cast creation (with per-character scale), sets from the background manifest.
import json, os
from kit30 import *
import kit30 as K
import lines as L

SCALE = {'Evan': 1.333, 'Erzo': 1.333, 'Sasaki': 1.333, 'Ashura': 1.333, 'Luna': 1.0, 'Hanane': 1.0, 'Ink': 1.0,
         'Darky': 1.0, 'Metallix': 1.0, 'Kevin': 1.333, 'Ines': 1.333, 'Lucas': 1.333, 'Raven': 0.85}
BG = FILM + '/bg'
MAN = json.load(open(BG + '/manifest.json')) if os.path.exists(BG + '/manifest.json') else {}
HD = FILM + '/hd'

def mk(name, x, face='R', z=0, frm=0, to=None, anim='idle', y=G, char=None, scale=None):
    return Actor(name, char or name, x, y=y, face=face, z=z, frm=frm, to=to, scale=SCALE.get(char or name, 1.0) if scale is None else scale, anim=anim)

def bgpath(f):
    return f if f.startswith('/') else os.path.join(BG, f)

def set2d(key, frm=None, to=None, skip=()):
    """add the layers of a 2D set; returns its manifest entry (anchors...)"""
    m = MAN[key]
    for l in m['layers']:
        if any(s in l['file'] for s in skip): continue
        layer(bgpath(l['file']), parallax=l.get('parallax', 1.0), front=l.get('front', False), x=l.get('x', 0), y=l.get('y', 0),
              scale=l.get('scale', 1.0), frm=frm, to=to, repeatX=l.get('repeatX', False), name=os.path.basename(l['file']))
    return m

def set3d(key, frm=None, to=None, **over):
    m = dict(MAN[key]); m.update(over)
    return env3d(key, bgpath(m['sky']), bgpath(m['ground']), [dict(o, file=bgpath(o['file'])) for o in m.get('objects', [])],
                 skyRow=m.get('skyRow', 236), tile=m.get('tile', 1), fog=m.get('fog', '#808080'), fogNear=m.get('fogNear', 500),
                 fogFar=m.get('fogFar', 2600), frm=frm, to=to, skyStretch=m.get('skyStretch', 3))

def hdp(name): return f'{HD}/{name}.png'
def toast(f, name, dur=120, slot=0):
    """a Discord notification sliding in at the top right (slot = how many are already stacked)"""
    overlay(f, dur, hdp(name), x=0.985, y=0.03 + 0.085 * slot, w=0.40, anchor='tr', slide='left', dist=0.05, fadeIn=8, fadeOut=10)
    sfx('notif_pop', f, -8)
def hud(f, name, dur=90, x=0.5, y=0.5, w=0.42, anchor='center', sound='scan_beep'):
    overlay(f, dur, hdp(name), x=x, y=y, w=w, anchor=anchor, pop=True, fadeIn=6, fadeOut=6)
    glitch(f, 4, 0.35, blocks=False)
    if sound: sfx(sound, f, -8)

_last = {}
def last_state(scene, name):
    """(x, y, faceLR) of an actor at the end of an earlier scene (continuity between scene files)"""
    if scene not in _last:
        P = json.load(open(f'{FILM}/scenes/{scene}.srush'))
        _last[scene] = {a['name']: a for a in P['scene']['actors']}
    a = _last[scene][name]
    k = a['keys']
    x = k['x'][-1]['v'] if k['x'] else 240
    y = k['y'][-1]['v'] if k['y'] else G
    fl = k['flip'][-1]['v'] if k['flip'] else False
    return x, y, 'L' if fl else 'R'
