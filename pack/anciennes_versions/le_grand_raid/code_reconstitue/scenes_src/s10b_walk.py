# S10b — Metallix's challenge ("la cour. maintenant."), then the walk down the red corridor towards the courtyard.
# They come out of the ARCHIVES (door cx 2020) and walk left, past SALLE STAFF (1540) and #annonces (1060).
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set2d('couloir', variant='red_alert')
amb('alarm_siren_loop', 0, 99999, db=-30)
X0 = {'Evan': 1952, 'Sasaki': 1986, 'Hanane': 2020, 'Erzo': 2056, 'Luna': 2092, 'Ashura': 2128}
A = {n: mk(n, x, 'L', z=2 + k % 3) for k, (n, x) in enumerate(X0.items())}
ev, ss, hn, ez, lu, ash = (A[n] for n in X0)
dk = mk('Darky', 2042, 'L', z=0, anim='egg_mobile_fly', y=164); A['Darky'] = dk
GROUP = list(A)
WALKERS = ['Evan', 'Hanane', 'Erzo', 'Luna', 'Sasaki', 'Darky']
for n in X0: A[n].pose(0, 'guard' if A[n].has('guard') else 'idle')

# ---- the archive smokes behind them; Metallix's message
fx('fade', 0, 16, mode='in', color='#000000')
for k in range(0, 120, 6):
    dust(k, 2020 + (k * 13) % 30 - 15, 0, size=10, count=2, y=196, color='#5a3434')
sfx('rumble', 0, -14, dur=60, fade_out=30)
hold_shot(40, WALKERS, 'group')
f = 34
toast(f, 'msg_metallix_cour', 170)
for n in X0: A[n].pose(f + 8, pick(A[n], 'surprised/shocked') or 'idle')
hold_shot(36, ['Evan', 'Hanane', 'Erzo', 'Luna'], 'group')
script(L.WALK_A, group=GROUP)

# ---- the walk
V = 1.1                                                              # px per frame, everyone the same pace
WSPD = {n: v * 1.1 / 1.3 for n, v in {'Evan': 0.95, 'Hanane': 0.72, 'Erzo': 0.87, 'Luna': 0.8, 'Sasaki': 0.75}.items()}   # walk-cycle speed matching V
WALK = {}                                                            # name -> (f0, x0) while walking
def xat(a, f):
    if a.name in WALK:
        f0, x0 = WALK[a.name]
        return x0 - V * max(0, f - f0)
    return a.pos(f)[0]
def go(a, f0):
    x0 = xat(a, f0)
    a.face(f0, 'L'); a.x(f0, x0, 'linear'); WALK[a.name] = (f0, x0)
    if a.name == 'Darky': a.play(f0, 'egg_mobile_fly')
    else: a.play(f0, 'walk', speed=WSPD[a.name])
def halt(a, f, pose='idle'):
    x = xat(a, f); a.x(f, x, 'linear'); WALK.pop(a.name, None)
    if pose: a.pose(f, pose)
    return x
def catch_up(a, f, slot, run=4.2):
    """run to `slot` px behind Evan, then walk again"""
    xa = xat(a, f); xe = xat(ev, f)
    t = max(10, int((xa - xe - slot) / (run - V)))
    a.face(f, 'L'); a.play(f, 'run'); a.x(f, xa, 'linear')
    tgt = xe - V * t + slot
    a.x(f + t, tgt, 'linear')
    go(a, f + t)
    return f + t
def wline(who, text, track=None, zmin=2.6, zmax=3.0, extra=0, gap=10, dy=0.0):
    """a line said while walking: no pose change (the walk goes on), a camera that tracks the speaker"""
    f0 = T[0]; d = line_dur(text, extra)
    blip(who, f0); sub(who, text, f0, f0 + d)
    shot(f0, f0 + d, who=track or [who], zmin=zmin, zmax=zmax, dy=dy, smooth=8, omega=5)
    T[0] = f0 + d + gap
    return f0, f0 + d
def still_line(who, text, f, names, kind='close', extra=0, gap=10, push=0.0):
    d = line_dur(text, extra)
    blip(who, f); sub(who, text, f, f + d)
    cx, cy, z = frame_for(names, kind, f)
    shot(f, f + d, center=(cx, cy), zoom=(z, z * (1 + push)) if push else z, ease='linear')
    T[0] = f + d + gap

# Ashura doesn't walk: he teleports ahead of the group and waits, arms crossed, until Evan reaches him
AHEAD, NEAR = 170, 40
HOPS = []                                                            # (vanish frame, reappear frame, x)
def hop(f):
    x = ash.pos(f)[0]; ash.x(f, x, 'linear')
    ash.face(f, 'L'); ash.once(f, 'teleport_out'); sfx('teleport', f, -12)
    n = ash.anim_len('teleport_out'); ash.hide(f + n)
    g = f + n + 6
    nx = xat(ev, g) - AHEAD
    ash.x(g - 1, x, 'step'); ash.x(g, nx, 'linear'); ash.face(g, 'L')
    ash.show(g); ash.play(g, 'teleport_in', 1, 'once'); sfx('teleport', g, -13)
    ash.pose(g + ash.anim_len('teleport_in') - 2, 'cross_arms')
    HOPS.append((f, g, nx))
    return g
def hops_until(fmax):
    """keep hopping each time Evan gets within NEAR px, until fmax"""
    while True:
        g, x = HOPS[-1][1], HOPS[-1][2]
        nxt = g + int((xat(ev, g) - x - NEAR) / V)
        if nxt > fmax: return
        hop(nxt)

f = T[0]
FW = f
music('battle_five_armies', f - 30, f + 2600, db=-17, fade_in=60, fade_out=60)
for n, d in (('Evan', 0), ('Sasaki', 3), ('Hanane', 6), ('Erzo', 9), ('Luna', 12), ('Darky', 6)):
    go(A[n], f + d)
hop(f + 22)
# low tracking shot: they walk out of the smoke
shot(f, f + 70, who=['Evan', 'Hanane', 'Erzo', 'Luna', 'Sasaki'], zmin=1.6, zmax=1.9, dy=10, smooth=8, omega=5)
T[0] = f + 70
for ln in L.WALK_B.strip().splitlines():
    who, txt = ln.split(':', 1); wline(who.strip(), txt.strip())

# ---- SALLE STAFF: Erzo stops and looks at the door (seen from behind); Luna stops beside him
f0e, x0e = WALK['Erzo']
fs = max(T[0], int(f0e + (x0e - 1556) / V))
shot(T[0], fs, who=['Erzo', 'Luna'], zmin=2.0, zmax=2.4, smooth=8, omega=5)
hops_until(fs)
halt(ez, fs, 'back')
f0l, x0l = WALK['Luna']
fl = max(fs + 4, int(f0l + (x0l - 1584) / V))
lx = halt(lu, fl, None); lu.face(fl, 'L'); lu.pose(fl, 'idle')
CX = (1556 + lx) / 2 - 8
shot(fs, fl + 30, center=(CX, 158), zoom=(1.9, 2.0), ease='linear')
f = fl + 30
blip('Luna', f); d = line_dur('tu la retrouveras, ta salle.', 6); sub('Luna', 'tu la retrouveras, ta salle.', f, f + d)
shot(f, f + d, center=(CX, 158), zoom=(2.0, 2.15), ease='linear')
f += d + 14
ez.face(f, 'R'); ez.pose(f, 'idle')
still_line('Erzo', "j'ai rien dit.", f, ['Erzo'], 'close', extra=4, gap=4)
g = T[0]
hops_until(g)
ge = catch_up(ez, g, 104); gl = catch_up(lu, g + 6, 140)
shot(g, max(ge, gl), who=['Erzo', 'Luna'], zmin=1.7, zmax=2.1, smooth=8, omega=5)
T[0] = max(ge, gl)
hops_until(T[0] + 40)

# ---- Sasaki and Ashura's teleports
wline('Sasaki', 'pourquoi ashura il marche pas comme tout le monde ?', track=['Sasaki', 'Hanane', 'Evan'], zmin=1.8, zmax=2.3)
# Ashura answers in his own frame while he waits, then vanishes again as Evan reaches him
hops_until(T[0] + 300)
LD = line_dur('je marche pas. je me téléporte.', 6)
for k in range(len(HOPS) - 1):
    s0 = max(T[0], HOPS[k][1] + 8)
    if s0 + LD <= HOPS[k + 1][0] - 2: break
g_next = HOPS[k + 1][0]
if s0 > T[0]: shot(T[0], s0, who=['Evan', 'Hanane', 'Sasaki'], zmin=1.8, zmax=2.2, smooth=8, omega=5)
blip('Ashura', s0); sub('Ashura', 'je marche pas. je me téléporte.', s0, s0 + LD)
cx, cy, z = frame_for(['Ashura'], 'close', s0)
shot(s0, g_next + 14, center=(cx, cy), zoom=z)
T[0] = g_next + 14
wline('Luna', "il fait ça depuis l'archive. ça me rend folle.", track=['Luna', 'Erzo'], zmin=2.2, zmax=2.6)

# ---- Sasaki, right behind Evan, apologises
wline('Sasaki', 'evan... pour le lien... je suis désolé.', track=['Sasaki', 'Evan'], zmin=2.3, zmax=2.7, extra=8)
wline('Evan', 'on en parle après.', track=['Evan', 'Sasaki'], zmin=2.4, zmax=2.8, extra=6, gap=14)

# ---- they stop. Low angle on Evan. Then they run for the courtyard.
f = T[0]
hops_until(f - 30)
if HOPS[-1][1] < f - 40 and xat(ev, f) - HOPS[-1][2] < 60:
    AHEAD = 90; hop(f - 24)
for n in ('Evan', 'Hanane', 'Erzo', 'Luna', 'Sasaki'): halt(A[n], f, 'idle')
dkx = halt(dk, f, None)
for k in range(0, f - FW, 30): dk.y(FW + k, 164 + (2 if (k // 30) % 2 else -2), 'smooth')
dk.y(f, 164, 'linear')
hold_shot(30, ['Evan', 'Hanane', 'Erzo', 'Sasaki'], 'group', dy=12)
f = T[0]
ev.face(f, 'L'); ev.pose(f, 'idle')
d = line_dur('ce soir, ce robot de merde dégage.', 10)
blip('Evan', f); sub('Evan', 'ce soir, ce robot de merde dégage.', f, f + d)
shot(f, f + d, who=['Evan'], zoom=(3.0, 3.3), dy=10, ease='linear')
T[0] = f + d + 4
f = T[0]
for k, n in enumerate(['Evan', 'Hanane', 'Erzo', 'Luna', 'Sasaki']):
    a = A[n]; a.face(f, 'L'); a.play(f + k * 2, 'run'); a.move(f + k * 2, f + 70 + k * 2, a.pos(f)[0] - 360, e='in')
dk.move(f + 4, f + 60, dkx - 380, 158, e='in'); sfx('rocket_flyby', f + 4, -8)
if ash.T['opacity'].at(f) > 0.5:
    ash.x(f + 6, ash.pos(f)[0], 'linear'); ash.once(f + 6, 'teleport_out'); sfx('teleport', f + 6, -10)
    ash.hide(f + 6 + ash.anim_len('teleport_out'))
shot(f, f + 50, center=(ev.pos(f)[0] - 40, 160), zoom=1.9, ease='linear')
END = f + 50
flash(END - 6, 6, '#ffffff', 0.7)
save('s10b_walk', END)
