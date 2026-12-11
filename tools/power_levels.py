"""Vidéo « battle de power levels » (à la manière des vidéos « all forms power levels ») à partir de
story/power_levels/battle.json : deux persos face à face (sprites des films), deux barres animées, « Nom [Forme] » et
(moment de l'histoire) sous chacun, un côté qui change à chaque étape ; cartons de chapitre ; classement final.

  python3 -I tools/power_levels.py                 rendu complet -> out/power_levels/FPE_Power_Levels.mp4
  python3 -I tools/power_levels.py png 12.5 300    images de contrôle aux instants donnés (s)
  python3 -I tools/power_levels.py plan            durée et liste des segments
Son : uniquement des musiques existantes du projet (crédits en fin de vidéo et dans le fichier _credits.txt) + un léger
souffle réel (combat/whoosh) à chaque changement.
"""
import json, math, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
W, H, FPS = 1920, 1080, 30
OUT = os.environ.get('PL_OUT') or os.path.join(ROOT, 'out', 'power_levels')
DATA = os.environ.get('PL_DATA') or os.path.join(ROOT, 'story', 'power_levels', 'battle.json')
FONT = os.path.join(ROOT, 'assets', 'fonts')
STEP_S, FIRST_S, CARD_S = 3.6, 4.2, 3.2
RANK_EACH_S, RANK_HOLD_S, OUTRO_S, INTRO_S = 1.1, 7.0, 9.0, 8.0

# couleur de chaque perso (sous-titres des films) : remplissage, contour
COL = {'evan': '#2f6bff', 'erzo': '#fd3a1a', 'ashura': '#f71f22', 'hanane': '#19c219', 'luna': '#c9a3e0', 'darky': '#ec4c1c',
       'ink': '#9aa8b6', 'sasaki': '#ffa400', 'metallix': '#d02020', 'chann': '#f0b070', 'chronox': '#9a5cff', 'maitre': '#d8c070',
       'admin': '#4a56d8', 'sans': '#4a56d8', 'itsu': '#5aa8ff', 'alfa': '#b05ce0'}


def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def base_key(cle):
    c = cle.lower()
    for p in ('super', 'dark', 'hyper'):
        if c.startswith(p): c = c[len(p):]
    c = c.rstrip('0123456789').replace('_alt', '')
    return {'fond': 'fond', 'sans': 'admin'}.get(c, c)


def bar_color(p):
    f = (p.get('forme', '') + ' ' + p.get('cle', '')).lower()
    if 'dark' in f or 'sombre' in f: return hexrgb('#7a2cff')
    if 'hyper' in f: return hexrgb('#e8f4ff')
    if 'super' in f or 'doré' in f or 'dore' in f: return hexrgb('#ffc21a')
    return hexrgb(COL.get(base_key(p.get('cle', '')), '#c0c0c0'))


# ------------------------------------------------------------------------------------------------ nombres en français
UNITES = [(1e30, 'quintillion'), (1e27, 'quadrilliard'), (1e24, 'quadrillion'), (1e21, 'trilliard'), (1e18, 'trillion'),
          (1e15, 'billiard'), (1e12, 'billion'), (1e9, 'milliard'), (1e6, 'million')]


def fr_nombre(v):
    v = float(v)
    for u, nom in UNITES:
        if v >= u:
            x = v / u
            s = f'{x:.3g}' if x < 1000 else f'{x:,.0f}'.replace(',', ' ')
            if 'e' in s: s = f'{x:.0f}'
            s = s.replace('.', ',')
            return s, nom + ('s' if x >= 2 else '')
    return f'{int(round(v)):,}'.replace(',', ' '), ''


# ------------------------------------------------------------------------------------------------ texte
_FC = {}


def font(nom, taille):
    k = (nom, taille)
    if k not in _FC: _FC[k] = ImageFont.truetype(os.path.join(FONT, nom), taille)
    return _FC[k]


_TC = {}


def texte(s, taille, coul=(255, 255, 255), contour=(0, 0, 0), ep=None, nom='Montserrat-ExtraBold.ttf', larg=None, maxl=3):
    """-> image RGBA (numpy) du texte, contour extérieur, retour à la ligne si plus large que larg (jamais rogné)"""
    k = (s, taille, coul, contour, ep, nom, larg, maxl)
    if k in _TC: return _TC[k]
    ep = max(2, int(taille * 0.11)) if ep is None else ep
    while True:
        f = font(nom, taille)
        lignes = [s]
        if larg:
            mots, lignes, cur = s.split(' '), [], ''
            for m in mots:
                t = (cur + ' ' + m).strip()
                if f.getlength(t) + 2 * ep <= larg or not cur: cur = t
                else: lignes.append(cur); cur = m
            lignes.append(cur)
        wmax = max(f.getlength(l) for l in lignes) + 2 * ep
        if larg and (wmax > larg or len(lignes) > maxl) and taille > 14:
            taille = int(taille * 0.92); ep = max(2, int(taille * 0.11)); continue
        break
    asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.02)
    im = Image.new('RGBA', (int(wmax) + 4, lh * len(lignes) + 2 * ep + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lignes):
        x = (im.width - f.getlength(l)) / 2
        d.text((x, ep + i * lh), l, font=f, fill=coul + (255,), stroke_width=ep, stroke_fill=contour + (255,))
    a = np.asarray(im).astype(np.float32) / 255.0
    _TC[k] = a
    return a


def coller(dst, src, cx, cy, alpha=1.0, ancre='c'):
    """colle src (RGBA float 0..1) dans dst (RGB float 0..1) ; ancre 'c' centre, 'b' bas-centre, 't' haut-centre"""
    h, w = src.shape[:2]
    x0 = int(round(cx - w / 2))
    y0 = int(round(cy - (h / 2 if ancre == 'c' else (h if ancre == 'b' else 0))))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb or alpha <= 0: return
    s = src[ya - y0:yb - y0, xa - x0:xb - x0]
    a = s[..., 3:4] * alpha
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + s[..., :3] * a


# ------------------------------------------------------------------------------------------------ sprites
_SH, _BX, _SP = {}, {}, {}
SPRITE_H, SPRITE_WMAX = 500, 560


def sprite(cle, image, regarde, vers):
    """sprite agrandi (pixels nets) tourné vers 'D' ou 'G' -> RGBA float"""
    k = (cle, image, regarde, vers)
    if k in _SP: return _SP[k]
    d = os.path.join(ROOT, 'assets', 'sprites', cle)
    if cle not in _SH:
        _SH[cle] = np.asarray(Image.open(os.path.join(d, 'sheet_rgba.png')).convert('RGBA'))
        _BX[cle] = {b['id']: b for b in json.load(open(os.path.join(d, 'boxes.json')))['boxes']}
    b = _BX[cle].get(image)
    if b is None:
        b = max(_BX[cle].values(), key=lambda b: b['area']); print('  [image absente]', cle, image, '->', b['id'])
    im = _SH[cle][b['y']:b['y'] + b['h'], b['x']:b['x'] + b['w']]
    ys, xs = np.nonzero(im[..., 3] > 8)
    if len(ys): im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = min(SPRITE_H / im.shape[0], SPRITE_WMAX / im.shape[1])
    s = max(1, math.floor(s)) if s >= 1 else s
    im = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_NEAREST)
    if (regarde or 'G').upper() != vers: im = im[:, ::-1]
    a = im.astype(np.float32) / 255.0
    # ombre douce sous le perso
    _SP[k] = a
    return a


# ------------------------------------------------------------------------------------------------ fonds
def fonds():
    """fonds pâles et flous tirés des deux films (comme le champ de bataille délavé de la référence)"""
    os.makedirs(OUT, exist_ok=True)
    res = {}
    for nom, vid, ts in (('film1', 'out/livraison/Le_Grand_Raid.mp4', (300, 900, 1500)),
                         ('film2', 'out/livraison2/FPE_Le_Dernier_Fondateur.mp4', (600, 2400, 4200)),
                         ('final', 'out/livraison2/FPE_Le_Dernier_Fondateur.mp4', (5000,))):
        p = os.path.join(OUT, f'fond_{nom}.png')
        if not os.path.exists(p):
            acc = None
            for t in ts:
                r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', os.path.join(ROOT, vid), '-frames:v', '1',
                                    '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
                if len(r.stdout) == W * H * 3:
                    fr = np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3).astype(np.float32)
                    acc = fr if acc is None else acc
                    break
            if acc is None: acc = np.full((H, W, 3), 128, np.float32)
            b = cv2.GaussianBlur(acc, (0, 0), 22)
            b = b * 0.45 + 255 * 0.55
            v = np.linspace(1.0, 0.92, H)[:, None, None]
            cv2.imwrite(p, cv2.cvtColor(np.clip(b * v, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        res[nom] = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    return res


# ------------------------------------------------------------------------------------------------ plan
def plan(data):
    segs, t = [], 0.0
    segs.append(dict(type='intro', t0=t, d=INTRO_S, titre=data.get('titre', 'Power Levels'))); t += INTRO_S
    prev = None
    for ci, ch in enumerate(data['chapitres']):
        fond = 'film1' if ('film 1' in ch['titre'].lower() or 'film1' in ch['titre'].lower()) else 'film2'
        segs.append(dict(type='chapitre', t0=t, d=CARD_S, titre=ch['titre'], sous=ch.get('sous_titre', ''), fond=fond)); t += CARD_S
        prev = None
        for ei, e in enumerate(ch['etapes']):
            d = FIRST_S if prev is None else STEP_S
            segs.append(dict(type='etape', t0=t, d=d, e=e, prev=prev, fond=fond, chap=ch['titre'], idx=ei)); t += d
            prev = e
    cf = data.get('classement_final') or []
    if cf:
        d = 3.0 + RANK_EACH_S * len(cf) + RANK_HOLD_S
        segs.append(dict(type='classement', t0=t, d=d, liste=sorted(cf, key=lambda p: p['pl']))); t += d
    segs.append(dict(type='outro', t0=t, d=OUTRO_S)); t += OUTRO_S
    return segs, t


def ease(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3


# ------------------------------------------------------------------------------------------------ rendu d'une image
BAR_W, BAR_GAP, BASE_Y, BAR_HMAX, BAR_HMIN = 200, 18, 868, 640, 64
LX, RX = 360, 1560


def barre(img, x0, h, coul, alpha=1.0):
    h = int(h)
    if h <= 0: return
    y0 = BASE_Y - h
    top = np.array([0.06, 0.05, 0.08])
    c = np.array(coul, np.float32) / 255.0
    g = np.linspace(0, 1, h)[:, None] ** 0.9
    col = top[None, :] * (1 - g) + c[None, :] * g
    reg = img[y0:BASE_Y, x0:x0 + BAR_W]
    reg[:] = reg * (1 - alpha) + col[:, None, :] * alpha
    # liseré clair à gauche et filet sombre
    img[y0:BASE_Y, x0:x0 + 3] = img[y0:BASE_Y, x0:x0 + 3] * 0.5 + 0.5
    img[y0:y0 + 2, x0:x0 + BAR_W] = 0.15


def nombre_img(v):
    s, u = fr_nombre(v)
    a = texte(s, 46 if len(s) < 8 else 38)
    if not u: return a
    b = texte(u, 30)
    w = max(a.shape[1], b.shape[1]); h = a.shape[0] + b.shape[0] - 6
    out = np.zeros((h, w, 4), np.float32)
    out[:a.shape[0], (w - a.shape[1]) // 2:(w - a.shape[1]) // 2 + a.shape[1]] = a
    yb = a.shape[0] - 6
    reg = out[yb:yb + b.shape[0], (w - b.shape[1]) // 2:(w - b.shape[1]) // 2 + b.shape[1]]
    m = b[..., 3:4]; reg[:] = reg * (1 - m) + b * m
    return out


def nettoie_moment(m):
    import re
    m = re.sub(r'\b(sc\.|scène|scene)\s*\d+\s*(bis)?\s*[:,—-]?\s*', '', m, flags=re.I)
    return re.sub(r'\s{2,}', ' ', m).replace('— :', '—').strip(' ,')


def etiquette(p):
    forme = p['forme'].strip().strip('[]').strip().replace('[', '(').replace(']', ')')
    l1 = texte(f"{p['perso']} [{forme}]", 38, larg=620, maxl=2)
    l2 = texte(f"( {nettoie_moment(p['moment'])} )", 26, coul=(30, 30, 40), contour=(255, 255, 255), ep=3, nom='Montserrat-Bold.ttf', larg=640, maxl=2)
    return l1, l2


def entete(img, chap):
    coller(img, texte('FPE — TOUS LES POWER LEVELS', 30, coul=(255, 255, 255), contour=(20, 20, 60)), W / 2, 30)
    if chap: coller(img, texte(chap, 26, coul=(40, 40, 60), contour=(255, 255, 255), ep=3, nom='Montserrat-Bold.ttf', larg=1400), W / 2, 72)


def rendu_etape(img, sg, u):
    e, prev = sg['e'], sg['prev']
    entete(img, sg['chap'])
    for cote, X, vers in (('gauche', LX, 'D'), ('droite', RX, 'G')):
        p = e[cote]; q = prev[cote] if prev else None
        change = q is None or (q.get('perso'), q.get('forme'), q.get('image'), q.get('moment'), q.get('pl')) != \
            (p.get('perso'), p.get('forme'), p.get('image'), p.get('moment'), p.get('pl'))
        same_look = q is not None and (q.get('cle'), q.get('image')) == (p.get('cle'), p.get('image'))
        if change and q is not None and u < 0.35 and not same_look:
            a = 1 - ease(u / 0.35)
            coller(img, sprite(q['cle'], q['image'], q.get('regarde'), vers), X, BASE_Y + 10 * (1 - a), a, 'b')
            l1, l2 = etiquette(q); coller(img, l1, X, BASE_Y + 22, a, 't'); coller(img, l2, X, BASE_Y + 22 + l1.shape[0] - 4, a, 't')
            continue
        a = 1.0
        sc = 1.0
        if change and not same_look:
            a = ease((u - (0.35 if q is not None else 0.0)) / 0.35)
            sc = 0.94 + 0.06 * a
        sp = sprite(p['cle'], p['image'], p.get('regarde'), vers)
        if sc < 0.999:
            sp = cv2.resize(sp, (max(1, int(sp.shape[1] * sc)), max(1, int(sp.shape[0] * sc))), interpolation=cv2.INTER_NEAREST)
        coller(img, sp, X, BASE_Y, a, 'b')
        l1, l2 = etiquette(p)
        la = a if (change and not same_look) else (ease(u / 0.3) if change else 1.0)
        coller(img, l1, X, BASE_Y + 22, la, 't'); coller(img, l2, X, BASE_Y + 22 + l1.shape[0] - 4, la, 't')
    # barres
    vals = [e['gauche']['pl'], e['droite']['pl']]
    pv = [prev['gauche']['pl'], prev['droite']['pl']] if prev else [0, 0]
    k = ease((u - 0.3) / 0.75) if prev else ease(u / 0.9)
    m_new, m_old = max(vals), max(pv) if prev else max(vals)
    for i, (cote, x0) in enumerate((('gauche', W // 2 - BAR_GAP // 2 - BAR_W), ('droite', W // 2 + BAR_GAP // 2))):
        hn = max(BAR_HMIN, BAR_HMAX * vals[i] / m_new) if vals[i] > 0 else 0
        ho = (max(BAR_HMIN, BAR_HMAX * pv[i] / m_old) if pv[i] > 0 else 0) if prev else 0
        h = ho + (hn - ho) * k
        barre(img, x0, h, bar_color(e[cote]))
        # valeur affichée : compte progressif (échelle log) vers la nouvelle valeur
        a_, b_ = max(1.0, pv[i]), max(1.0, vals[i])
        v = math.exp(math.log(a_) + (math.log(b_) - math.log(a_)) * k) if prev and pv[i] != vals[i] else vals[i]
        if not prev: v = vals[i] * k
        if v >= 1:
            ni = nombre_img(v)
            yc = BASE_Y - h + 20 + ni.shape[0] / 2
            if h < ni.shape[0] + 40: yc = BASE_Y - h - 14 - ni.shape[0] / 2
            coller(img, ni, x0 + BAR_W / 2, yc, min(1.0, k * 3) if not prev else 1.0)
    # ligne de base
    img[BASE_Y:BASE_Y + 3, W // 2 - BAR_W - 60:W // 2 + BAR_W + 60] = 0.25
    if e.get('info'):
        coller(img, texte(e['info'], 28, coul=(255, 255, 255), contour=(20, 20, 60), ep=4, nom='Montserrat-Bold.ttf', larg=520),
               W / 2, 960, ease(u / 0.4), 't')


def rendu_classement(img, sg, t):
    L = sg['liste']; n = len(L)
    coller(img, texte('CLASSEMENT FINAL', 64, coul=(255, 210, 40), contour=(40, 20, 0)), W / 2, 60)
    coller(img, texte('chacun à sa puissance maximale atteinte dans les deux films', 28, coul=(40, 40, 60), contour=(255, 255, 255),
                      ep=3, nom='Montserrat-Bold.ttf'), W / 2, 118)
    ncol = 1 if n <= 10 else 2
    par_col = math.ceil(n / ncol)
    top, bot = 160, 1060
    rowh = min(110, (bot - top) / max(1, par_col))
    colw = W / ncol
    vmax = max(p['pl'] for p in L)
    lmax = math.log10(vmax + 1)
    fs = int(min(30, rowh * 0.34)) if ncol == 1 else int(min(24, rowh * 0.3))
    for i, p in enumerate(L):                                   # révélés du plus faible au plus fort
        ti = 3.0 + RANK_EACH_S * i
        if t < ti: continue
        k = ease((t - ti) / 0.6)
        rang = n - i                                            # 1 = le plus fort, en haut de la 1re colonne
        c_, r_ = divmod(rang - 1, par_col)
        x_ = c_ * colw
        y = top + (r_ + 0.5) * rowh
        sp = sprite(p['cle'], p['image'], p.get('regarde'), 'D')
        s = min((rowh * 0.92) / sp.shape[0], (rowh * 1.3) / sp.shape[1])
        spi = cv2.resize(sp, (max(1, int(sp.shape[1] * s)), max(1, int(sp.shape[0] * s))), interpolation=cv2.INTER_AREA)
        coller(img, spi, x_ + 70, y, k)
        lw = colw * (0.30 if ncol == 2 else 0.27)
        coller(img, texte(f"{rang}. {p['perso']} [{p['forme'].strip().strip('[]').split('[')[0].split('(')[0].strip()}]", fs, larg=int(lw)), x_ + 140 + lw / 2, y, k)
        x0 = int(x_ + 150 + lw); wmax = int(colw - (x0 - x_) - (150 if ncol == 2 else 260))
        ww = int(wmax * (0.08 + 0.92 * math.log10(p['pl'] + 1) / lmax) * k)
        yb0, yb1 = int(y - rowh * 0.30), int(y + rowh * 0.30)
        c = np.array(bar_color(p), np.float32) / 255
        g = np.linspace(0, 1, max(1, ww))[None, :, None]
        img[yb0:yb1, x0:x0 + ww] = (np.array([0.06, 0.05, 0.08]) * (1 - g) + c * g)
        s_, u_ = fr_nombre(p['pl'])
        nt = texte((s_ + ' ' + u_).strip(), fs, larg=int(colw * 0.16) if ncol == 2 else None)
        coller(img, nt, x0 + ww + 10 + nt.shape[1] / 2, y, k)


def credits_musique(pistes):
    L = []
    try:
        from engine import kit
        for p in pistes:
            c = kit._credit_musique(os.path.relpath(p, ROOT))
            if c: L.append(f"« {c.get('titre', os.path.basename(p))} » — {c.get('auteur', '?')} ({c.get('licence', '?')})")
            else: L.append(f"« {os.path.splitext(os.path.basename(p))[0].replace('_', ' ')} » — musique du film 2 (fournie)")
    except Exception as ex:
        L = [os.path.basename(p) for p in pistes]
    return L


PISTES = ['assets/music/libres/05_bataille_epique/dream_raid_full.mp3',
          'assets/music/libres/05_bataille_epique/fight_them_until_we_cant.mp3',
          'assets/music/libres/05_bataille_epique/orbital_colossus_space_boss_battle.mp3',
          'assets/music/film2/ink_vs_chronox.mp3', 'assets/music/film2/one_minute_erzo.mp3',
          'assets/music/film2/evan_after_training_vs_chronox.mp3', 'assets/music/film2/dark_evan_dark_ashura_vs_chronox.mp3',
          'assets/music/film2/chronox_transformation.mp3', 'assets/music/libres/05_bataille_epique/arclight.mp3',
          'assets/music/libres/05_bataille_epique/vilified.mp3', 'assets/music/film2/dont_lose_hope.mp3']


def rendu(img_bg, segs, T, t, credits):
    sg = next((s for s in segs if s['t0'] <= t < s['t0'] + s['d']), segs[-1])
    u = t - sg['t0']
    img = img_bg[sg.get('fond', 'final')].copy()
    if sg['type'] == 'intro':
        a = ease(u / 0.8) * (1 - ease((u - sg['d'] + 0.6) / 0.6))
        coller(img, texte('FPE', 150, coul=(255, 210, 40), contour=(40, 20, 0), nom='Montserrat-Black.ttf'), W / 2, 380, a)
        coller(img, texte('TOUS LES POWER LEVELS', 84, coul=(255, 255, 255), contour=(20, 20, 60), nom='Montserrat-Black.ttf'), W / 2, 540, a)
        coller(img, texte('Film 1 « Le Grand Raid » + Film 2 « Le Dernier Fondateur » — rôles, transformations, entraînements et grosses '
                          'attaques, dans l\'ordre de l\'histoire', 34, coul=(30, 30, 50), contour=(255, 255, 255), ep=4,
                          nom='Montserrat-Bold.ttf', larg=1500), W / 2, 680, a)
        coller(img, texte('Règle : le rôle dans le serveur où l\'on se trouve fait la force — membre ×1 · staff ×3,5 · '
                          'fondateur ×5 · propriétaire ×6 (plus il y a de membres, plus il est fort)', 32, coul=(255, 255, 255),
                          contour=(20, 20, 60), nom='Montserrat-Bold.ttf', larg=1600), W / 2, 820, a)
    elif sg['type'] == 'chapitre':
        a = ease(u / 0.5) * (1 - ease((u - sg['d'] + 0.4) / 0.4))
        img *= 1 - 0.35 * a
        coller(img, texte(sg['titre'], 80, coul=(255, 210, 40), contour=(40, 20, 0), nom='Montserrat-Black.ttf', larg=1700), W / 2, 470, a)
        if sg['sous']:
            coller(img, texte(sg['sous'], 38, coul=(255, 255, 255), contour=(20, 20, 60), nom='Montserrat-Bold.ttf', larg=1500), W / 2, 590, a)
    elif sg['type'] == 'etape':
        rendu_etape(img, sg, u)
    elif sg['type'] == 'classement':
        rendu_classement(img, sg, u)
    else:
        a = ease(u / 0.8)
        coller(img, texte('Musiques', 44, coul=(255, 210, 40), contour=(40, 20, 0)), W / 2, 300, a)
        for i, l in enumerate(credits):
            coller(img, texte(l, 24, coul=(30, 30, 50), contour=(255, 255, 255), ep=3, nom='Montserrat-Bold.ttf', larg=1600), W / 2, 370 + i * 40, a)
        coller(img, texte('Persos : les membres du serveur — sprites des films FPE', 28, coul=(30, 30, 50), contour=(255, 255, 255),
                          ep=3, nom='Montserrat-Bold.ttf'), W / 2, 370 + len(credits) * 40 + 40, a)
    fin = T - t
    if fin < 1.0: img *= max(0.0, fin)
    if t < 0.6: img *= t / 0.6
    return img


# ------------------------------------------------------------------------------------------------ son
def bande_son(segs, T, wav):
    import soundfile as sf
    SR = 48000
    n = int(T * SR) + SR
    out = np.zeros((n, 2), np.float32)
    used, pos, xf = [], 0, int(3.0 * SR)
    for p in PISTES * 3:
        if pos >= n: break
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, p), '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'],
                           capture_output=True)
        x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
        if len(x) < 2 * xf: continue
        x[:xf] *= np.linspace(0, 1, xf)[:, None]; x[-xf:] *= np.linspace(1, 0, xf)[:, None]
        rms = np.sqrt(np.mean(x[::50] ** 2)) + 1e-9
        x *= 0.12 / rms
        m = min(len(x), n - pos)
        out[pos:pos + m] += x[:m]
        if p not in used: used.append(p)
        pos += len(x) - xf
    # léger souffle réel à chaque changement d'un perso
    try:
        from engine import audio
        wh = [audio.resolve(f'combat/whoosh/whoosh_tissu_0{i}') for i in range(1, 5)]
        wh = [w for w in wh if w]
        for j, s in enumerate(x for x in segs if x['type'] == 'etape'):
            if not wh: break
            y, sr = sf.read(wh[j % len(wh)], dtype='float32', always_2d=True)
            if sr != SR: y = cv2.resize(y, (y.shape[1], int(len(y) * SR / sr)))
            if y.shape[1] == 1: y = np.repeat(y, 2, 1)
            y = y / (np.abs(y).max() + 1e-9) * 0.10
            a = int(s['t0'] * SR); m = min(len(y), n - a)
            out[a:a + m] += y[:m]
    except Exception as ex:
        print('  souffles ignorés :', ex)
    fade = int(1.5 * SR); end = int(T * SR)
    out[end - fade:end] *= np.linspace(1, 0, fade)[:, None]; out[end:] = 0
    try:
        import pyloudnorm as pyln
        L = pyln.Meter(SR).integrated_loudness(out[:end])
        out *= 10 ** ((-16 - L) / 20)
    except Exception:
        pass
    pk = np.abs(out).max()
    if pk > 0.89: out *= 0.89 / pk
    sf.write(wav, out[:end], SR)
    return used


def main(argv):
    data = json.load(open(DATA, encoding='utf-8'))
    segs, T = plan(data)
    if argv[:1] == ['plan']:
        n = sum(len(c['etapes']) for c in data['chapitres'])
        print(f'{len(segs)} segments, {n} étapes, durée {T / 60:.1f} min'); return
    bg = fonds()
    os.makedirs(OUT, exist_ok=True)
    cred = credits_musique(PISTES)
    if argv[:1] == ['png']:
        for ts in argv[1:]:
            im = rendu(bg, segs, T, float(ts), cred)
            p = os.path.join(OUT, f'apercu_{float(ts):07.1f}.png')
            cv2.imwrite(p, cv2.cvtColor((np.clip(im, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)); print(p)
        return
    wav = os.path.join(OUT, 'bande_son.wav')
    used = bande_son(segs, T, wav)
    cred = credits_musique(used)
    vid = os.path.join(OUT, 'FPE_Power_Levels.mp4')
    N = int(T * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', vid], stdin=subprocess.PIPE)
    for f in range(N):
        im = rendu(bg, segs, T, f / FPS, cred)
        ff.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())
        if f % 900 == 0: print(f'  {f}/{N}', flush=True)
    ff.stdin.close(); ff.wait()
    with open(os.path.join(OUT, 'FPE_Power_Levels_credits.txt'), 'w', encoding='utf-8') as fh:
        fh.write('FPE — Tous les Power Levels — crédits\n\nMusiques :\n' + '\n'.join('- ' + c for c in cred) +
                 '\n\nBruitage : souffles réels de assets/sfx/combat/whoosh (voir assets/sfx/CREDITS-SONS.txt)\n')
    # chapitres
    with open(os.path.join(OUT, 'chapitres.txt'), 'w', encoding='utf-8') as fh:
        for s in segs:
            if s['type'] in ('chapitre', 'classement'):
                m, sec = divmod(int(s['t0']), 60)
                fh.write(f"{m}:{sec:02d} {s.get('titre', 'Classement final')}\n")
    print('->', os.path.relpath(vid, ROOT), f'{T / 60:.1f} min')


if __name__ == '__main__':
    main(sys.argv[1:])
