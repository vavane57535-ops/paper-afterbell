# Fight helpers on top of kit30: melee strikes with exact contact, projectiles carried by effect sprites.
from kit30 import *
import kit30 as K
_pid = [0]

def melee(att, dfn, f, anim, power='m', knock=None, mover='att', label=None, dfn_pose='hurt', after=None, body_ok=90,
          palette='feu', sound=None, frames=None, mode=None, contact=None, db=0.0):
    """att plays `anim` so that its contact frame lands at f on dfn (exact pixels). knock = ('slide', dx, dur) |
    ('fly', dx, h, dur, spin). Returns the contact point."""
    att.face_to(f - 12, dfn)
    idx = contact if contact is not None else contact_idx(att, anim)
    strike(att, f, anim, idx)
    pt = touch(att, f, None, dfn, ov=2, mover=mover, label=label or f'{att.name} {anim}', body_ok=body_ok)
    if dfn_pose: dfn.pose(f, pick(dfn, dfn_pose) or 'idle')
    if power in ('l', 'm'): hit_fx(f, pt, power, att, dfn, sound=sound, palette=palette, db=db)
    else: big_hit(f, pt, att, dfn, power, sound=sound, palette=palette, frames=frames, mode=mode, db=db)
    hs = {'l': 2, 'm': 4, 'h': 8, 'x': 12}[power]
    if knock:
        d = att.dirx(f)
        if knock[0] == 'slide': knock_slide(dfn, f + hs, d * knock[1], knock[2])
        else: knock_fly(dfn, f + hs, d * knock[1], knock[2], knock[3], spin=(knock[4] if len(knock) > 4 else 0) * d)
    if after: att.pose(f + hs + 6, after)
    return pt

def proj_actor(char, anim, x, y, f0, f1, face='R', z=8, scale=1.0):
    _pid[0] += 1
    a = Actor(f'proj{_pid[0]}', char, x, y=y, face=face, z=z, anim=None, scale=scale)
    a.hide(0); a.show(f0); a.play(f0, anim); a.hide(f1)
    return a

def shoot(att, f, anim, target, proj=None, fly=10, launch_at=None, y_off=-22, power='h', palette='violet', sound='energy_shot',
          hit_sound=None, dfn_pose='hurt_air', knock=('fly', 90, 30, 24, 0), orb_size=7, frames=None, mode=None):
    """att casts `anim`; at its release frame a projectile (an effect sprite (char, anim) or an energy orb) flies to target"""
    att.face_to(f, target)
    rel = launch_at if launch_at is not None else max(1, att.anim_len(anim) // 2)
    att.once(f, anim)
    f1 = f + rel
    ax, ay = att.pos(f1); tx, ty = target.pos(f1 + fly)
    d = 1 if tx > ax else -1
    p0 = (ax + d * 18, ay + y_off); p1 = (tx - d * 8, ty + y_off)
    if sound: sfx(sound, f1, -4)
    if proj:
        pa = proj_actor(proj[0], proj[1], p0[0], p0[1] + 10, f1, f1 + fly + 1, 'R' if d > 0 else 'L')
        pa.move(f1, f1 + fly, p1[0], p1[1] + 10, e='linear')
    else:
        projectile(f1, f1 + fly, p0, p1, size=orb_size, palette=palette)
    fh = f1 + fly
    if dfn_pose: target.pose(fh, pick(target, dfn_pose) or 'idle')
    if power in ('l', 'm'): hit_fx(fh, p1, power, att, target, sound=hit_sound, palette=palette)
    else: big_hit(fh, p1, att, target, power, sound=hit_sound, palette=palette, frames=frames, mode=mode)
    hs = {'l': 2, 'm': 4, 'h': 8, 'x': 12}[power]
    if knock:
        if knock[0] == 'slide': knock_slide(target, fh + hs, d * knock[1], knock[2])
        else: knock_fly(target, fh + hs, d * knock[1], knock[2], knock[3], spin=(knock[4] if len(knock) > 4 else 0) * d)
    return fh

def dash_to(act, f0, f1, x, anim='run', trail=None):
    act.face_to(f0, x); act.play(f0, anim); act.move(f0, f1, x, e='in')
    if trail: afterimages(act, f0, f1 - f0, trail)
    sfx('punch_swoosh', f0, -8)

def explosion(f, x, y, size=60, palette='feu', db=-2):
    fx('explosion', f, 26, x, y, size=size, palette=palette)
    fx('shockwave', f, 16, x, G - 1, behind=True, size=int(size * 1.4), flat=0.25, color='#fff2d8', thickness=3)
    sfx('explosion_big', f, db); shake(f, 18, 7); flash(f, 4, '#ffffff', 0.6); cam_punch(f, 0.25, 6)
