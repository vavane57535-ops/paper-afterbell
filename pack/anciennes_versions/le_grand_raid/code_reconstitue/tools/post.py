# Post-production: render scenes with SpriteRush, mix each scene's audio, write the ASS subtitles, assemble the film.
#   python3 post.py render s01 s02 ...     export the scenes' videos (1920x1080, silent)
#   python3 post.py mix s01 ...            mix the scenes' audio (48 kHz stereo WAV)
#   python3 post.py film s01 s02 ... --out NAME   concat + subtitles + audio -> final MP4
import json, os, sys, subprocess, math, glob, re
import numpy as np, scipy.io.wavfile as wf
sys.path.insert(0, os.path.dirname(__file__))
FILM = '/home/claude/work/film30'
SCN = FILM + '/scenes'
FPS, SR = 30, 48000
INFO = json.load(open(FILM + '/base30_info.json'))

def render(names, port=7861):
    from sr import api
    for n in names:
        api({'cmd': 'project.open', 'args': {'path': f'{SCN}/{n}.srush'}})
        r = api({'cmd': 'export.video', 'args': {'out': f'{SCN}/{n}.mp4', 'format': 'mp4', 'scale': 4, 'audio': False, 'quality': 'high'}})
        print('rendered', n, r.get('frames'), 'frames')

# ---------------- audio ----------------
_cache = {}
def load(path):
    if path in _cache: return _cache[path]
    tmp = f'/tmp/claude-0/mixcache/{abs(hash(path))}.wav'
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    if not os.path.exists(tmp):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_f32le', tmp], check=True)
    sr, x = wf.read(tmp)
    x = x.astype(np.float32)
    if x.ndim == 1: x = np.stack([x, x], 1)
    _cache[path] = x
    return x

KIND_DB = {'voice': -2.0, 'sfx': -3.0, 'amb': 0.0}
def mix_scene(name):
    meta = json.load(open(f'{SCN}/{name}.json'))
    n = int(meta['len'] / FPS * SR) + SR // 10
    buf = np.zeros((n, 2), np.float32)
    def put(x, s0, gain, pan=0.0):
        if s0 >= n: return
        if s0 < 0: x = x[-s0:]; s0 = 0
        m = min(len(x), n - s0)
        if m <= 0: return
        L = math.cos((pan + 1) * math.pi / 4) * math.sqrt(2); R = math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
        buf[s0:s0 + m, 0] += x[:m, 0] * gain * L
        buf[s0:s0 + m, 1] += x[:m, 1] * gain * R
    for e in meta['mix']:
        x = load(e['file'])
        off = int((e.get('offset') or 0) * SR)
        x = x[off:]
        if e.get('dur'):
            want = int(e['dur'] / FPS * SR)
            if e.get('loop') and len(x) < want:
                x = np.concatenate([x] * (want // max(1, len(x)) + 1))
            x = x[:want].copy()
            fo = int((e.get('fade_out') or 0) / FPS * SR)
            if fo > 0 and fo < len(x): x[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
            if e.get('loop'):
                fi = min(len(x) // 3, int(0.5 * SR)); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        g = 10 ** ((e.get('db', 0) + KIND_DB.get(e.get('kind', 'sfx'), 0)) / 20)
        put(x, int(e['f'] / FPS * SR), g, e.get('pan', 0))
    for m in meta['music']:
        x = load(m['file'])
        s0, s1 = int(m['f0'] / FPS * SR), int(m['f1'] / FPS * SR)
        off = int(m.get('offset', 0) * SR)
        want = s1 - s0
        y = x[off:off + want]
        if len(y) < want:   # loop the track if the cue is longer
            reps = [x[off:]] + [x] * (want // max(1, len(x)) + 1)
            y = np.concatenate(reps)[:want]
        y = y.copy()
        t = np.arange(len(y)) / SR
        db = np.full(len(y), float(m['db']))
        if m.get('keys'):
            kf = sorted(m['keys']); xs = [(f - m['f0']) / FPS for f, _ in kf]; ys = [v for _, v in kf]
            db = np.interp(t, xs, ys).astype(np.float32)
        g = 10 ** (db / 20)
        fi, fo = int(m['fade_in'] / FPS * SR), int(m['fade_out'] / FPS * SR)
        if fi: g[:fi] *= np.linspace(0, 1, fi)
        if fo: g[-fo:] *= np.linspace(1, 0, fo)
        y *= g[:, None]
        put(y, s0, 1.0)
    out = f'{SCN}/{name}.wav'
    wf.write(out, SR, buf)
    pk = float(np.abs(buf).max())
    print('mixed', name, f'{n / SR:.1f}s', 'peak', round(20 * math.log10(pk + 1e-9), 1), 'dB')
    return out

# ---------------- subtitles (ASS) ----------------
def ass_col(hexs, alpha=0):
    h = hexs.lstrip('#'); r, g, b = h[0:2], h[2:4], h[4:6]
    return f'&H{alpha:02X}{b}{g}{r}'.upper()
def ass_time(s):
    cs = int(round(s * 100)); h = cs // 360000; m = cs // 6000 % 60; ss = cs // 100 % 60; c = cs % 100
    return f'{h}:{m:02d}:{ss:02d}.{c:02d}'
def write_ass(entries, path):
    """entries: dicts with t0, t1 (seconds, global), who, text, pos ('bottom'|'top'|'hud'|'count'|'card'), name (bool)"""
    styles = []
    seen = set()
    def style_for(who):
        if who in seen: return who
        seen.add(who)
        fill, outl = INFO['subcol'].get(who, ('#ffffff', '#000000'))
        styles.append(f'Style: {who},Montserrat,66,{ass_col(fill)},&H000000FF,{ass_col(outl)},&H64000000,-1,0,0,0,100,100,0,0,1,5.5,0,2,330,330,70,1')
        return who
    ev = []
    for e in entries:
        pos = e.get('pos', 'bottom')
        if pos in ('hud', 'count', 'card'):
            st = {'hud': 'Hud', 'count': 'Count', 'card': 'Card'}[pos]
            txt = e['text']
        else:
            st = style_for(e['who'])
            txt = (f"{e['who']}: " if e.get('name', True) else '') + e['text']
            if pos == 'top': txt = r'{\an8}' + txt
        txt = txt.replace('\n', r'\N')
        ev.append(f"Dialogue: 0,{ass_time(e['t0'])},{ass_time(e['t1'])},{st},,0,0,0,,{txt}")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hud,Share Tech Mono,54,&H004030FF,&H000000FF,&H00000018,&H00000000,0,0,0,0,100,100,2,0,1,3,0,9,60,60,60,1
Style: Count,Share Tech Mono,64,&H004030FF,&H000000FF,&H00000010,&H00000000,0,0,0,0,100,100,3,0,1,4,0,7,70,70,60,1
Style: Card,Montserrat,58,&H00FFFFFF,&H000000FF,&H00140A1E,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,5,100,100,60,1
""" + '\n'.join(styles) + """

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(path, 'w').write(head + '\n'.join(ev) + '\n')

def film(names, out_name):
    off, entries, parts_v, parts_a = 0.0, [], [], []
    for n in names:
        meta = json.load(open(f'{SCN}/{n}.json'))
        for s in meta['subs']:
            entries.append(dict(s, t0=off + s['f0'] / FPS, t1=off + s['f1'] / FPS))
        parts_v.append(f'{SCN}/{n}.mp4'); parts_a.append(f'{SCN}/{n}.wav')
        off += meta['len'] / FPS
    # the deletion countdown: from the mark 'count_start' to 'count_end' (global times), 10:00 -> 00:01
    t_s = t_e = None; acc = 0.0
    for n in names:
        meta = json.load(open(f'{SCN}/{n}.json'))
        mk = meta.get('marks', {})
        if 'count_start' in mk: t_s = acc + mk['count_start'] / FPS
        if 'count_end' in mk: t_e = acc + mk['count_end'] / FPS
        if 'count_hide' in mk and t_e is None: pass
        acc += meta['len'] / FPS
    if t_s is not None and t_e is not None and t_e > t_s:
        D = t_e - t_s
        for v in range(600, 0, -1):
            a0 = t_s + (600 - v) / 599 * D; a1 = t_s + (601 - v) / 599 * D if v > 1 else t_e + 2.5
            entries.append({'t0': a0, 't1': min(a1, t_e + 2.5) if v > 1 else t_e + 2.5, 'who': '', 'text': f'SUPPRESSION DU SERVEUR : {v // 60:02d}:{v % 60:02d}', 'pos': 'count', 'name': False})
    ass = f'{FILM}/out/{out_name}.ass'
    os.makedirs(f'{FILM}/out', exist_ok=True)
    write_ass(entries, ass)
    lst = f'{FILM}/out/{out_name}_v.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts_v))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', f'{FILM}/out/{out_name}_v.mp4'], check=True)
    # audio: concat the scene mixes (each exactly its scene length)
    xs = []
    for n, p in zip(names, parts_a):
        meta = json.load(open(f'{SCN}/{n}.json'))
        sr, x = wf.read(p)
        xs.append(x[:int(round(meta['len'] / FPS * SR))])
    a = np.concatenate(xs).astype(np.float32)
    wf.write(f'{FILM}/out/{out_name}_a.wav', SR, a)
    final = f'{FILM}/out/{out_name}.mp4'
    vf = f"ass={ass}:fontsdir={FILM}/fonts"
    af = 'aresample=192000,volume=1.0,alimiter=limit=0.84:attack=3:release=80:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{FILM}/out/{out_name}_v.mp4', '-i', f'{FILM}/out/{out_name}_a.wav',
                    '-vf', vf, '-af', af, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', final], check=True)
    print('film', final, f'{off:.1f} s')
    return final

if __name__ == '__main__':
    cmd, args = sys.argv[1], sys.argv[2:]
    out = 'film'
    if '--out' in args:
        i = args.index('--out'); out = args[i + 1]; args = args[:i] + args[i + 2:]
    if cmd == 'render': render(args)
    elif cmd == 'mix':
        for n in args: mix_scene(n)
    elif cmd == 'film': film(args, out)
