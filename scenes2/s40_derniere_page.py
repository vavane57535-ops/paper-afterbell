"""s40 « La dernière page » (film 2, acte VII) — battements #0 à #23. Montage + narration + générique de fin.

  #0      la salle de réunion (r2 `reunion`, int_jour) : tout le monde discute, rit ; la caméra s'éloigne lentement.
  #1–20   le livre (r2 `livre`, lumière « blanche ») : il s'ouvre sur une page blanche, l'encre s'écrit, les illustrations à
          l'aquarelle se peignent (aides LV.*) ; narration d'Evan (#3…#19) :
          #4 Evan seul face à Chronox ; #6 les autres le rejoignent ; #8 reconstruction ; #10 souvenirs de tous, Alfa comprise
          (son avatar rond en silhouette lumineuse, jamais de sprite) ; #12 petit rire ; #14 tous devant l'école, Evan au
          milieu, sans aura ; #16–19 les dernières phrases s'écrivent, une page se tourne ; #20 le livre se ferme.
  #21–23  écran noir, carton « FIN », puis le GÉNÉRIQUE DE FIN (≈ 60 s) qui défile : titre, « avec » (noms du serveur),
          puis TOUS les crédits du film 2 (musiques, bruitages, voix, polices), construits au moment du build en fusionnant
          out/film2/s*_credits.txt (dédoublonnés, par section) + les sons de cette scène.
Musique : going_different_ways.mp3 (livre) -> générique « Play Now » (Anime-esque Intro-Outro Theme : morceau + pont ×2 + fin).

  python3 -I scenes2/s40_derniere_page.py build | png [images…] | (rien) -> out/film2/s40.mp4
"""
import os, sys, re, glob, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, paths, sprites
from engine import fx as _fx, gfx
from engine import decor2_lieu_livre as LV
from engine import s23_merci as m23
from engine.gfx import W, H

NOM = 's40'
FPS = 30
MUS_LIVRE = 'assets/music/libres/07_flashback_nostalgique/going_different_ways.mp3'
MUS_GEN = ['assets/music/libres/10_generique/anime_esque_intro_outro_play_now.ogg',
           'assets/music/libres/10_generique/anime_esque_intro_outro_pont_boucle.ogg',
           'assets/music/libres/10_generique/anime_esque_intro_outro_pont_boucle.ogg',
           'assets/music/libres/10_generique/anime_esque_intro_outro_fin.ogg']
CREDIT = ("« Going Different Ways » by Eric Matyas www.soundimage.org (Soundimage, attribution DANS la vidéo : générique) ; "
          "« Play Now » (Anime-esque Intro-Outro Theme : morceau + pont + fin) par Cleyton Kauffman (CC0, OpenGameArt)")
CAM = LV.CAMERAS
SONS = []                                   # bruitages de cette scène (repris dans le générique)


def son(D, nom, *a, **k):
    SONS.append(nom)
    return kit.sfx(D, nom, *a, **k)


# ================================================================================================ Alfa : avatar lumineux sur la page
@_fx.fx('s40_alfa')
def _alfa(dst, cam, age, dur, seed, p):
    a = float(np.clip((age + 1) / 30.0, 0, 1)) * (float(np.clip((dur - age) / 8.0, 0, 1)) if dur < 10 ** 6 else 1.0)
    if a <= 0.01: return
    x, dp, s = p['x'], p['d'], p['s']
    pt = LV._proj(cam)
    X, Y = pt(x, 0.0, dp + s * 0.5)
    gfx.glow(dst, float(X), float(Y), s * pt.z * 1.1, s * pt.z * 0.7, color=(150, 220, 255), gain=0.55 * a)
    pm = ui.avatar_pm('alfa', 160, '#f4e2b0')
    tex = pm.astype(np.float32); tex[..., 3] /= 255.0
    tex *= a
    Xs, Ys = LV._sol(pt, (x - s / 2, dp, x + s / 2, dp + s))
    LV._par_dessus(dst, tex, Xs, Ys)


# ================================================================================================ générique de fin (défilant)
def _section_lignes(fn, nom_sec):
    out, m = [], False
    for L in open(fn, encoding='utf-8'):
        L = L.rstrip('\n')
        if L and not L.startswith(' '):
            m = L.startswith(nom_sec); continue
        if m and L.strip(): out.append(L)
    return out


_COUPE = ('fichier ', 'deux extraits', 'extrait', 'http', 'Soundimage International', 'monté', 'lancé', 'Passage', 'ouverture puis')


def _propre(piece):
    parts = [q.strip() for q in piece.split(' — ')]
    keep = []
    for q in parts:
        if any(q.startswith(c) for c in _COUPE): break
        keep.append(q)
    s = ' — '.join(keep)
    s = re.sub(r'\s*\([^()]*[\u0400-\u04FF][^()]*\)', '', s)
    s = re.sub(r'\s*\((?:[^()]*attribution[^()]*)\)', '', s)
    s = re.sub(r'\s*\((?:lancée?|elle démarre|0 à|0–)[^()]*\)', '', s)
    return s.strip(' ;')


def _cle_titre(s):
    m = re.search(r'«\s*([^»]+?)\s*»', s)
    t = (m.group(1) if m else s).lower()
    if 'orbital colossus' in t: return 'orbital colossus'
    t = re.sub(r'[\(\[].*', '', t).split(' - ')[0].strip()
    return t


def _musiques(fichiers):
    res, cles, fournies = [], set(), []
    for fn in fichiers:
        for L in _section_lignes(fn, 'MUSIQUE'):
            if not L.startswith('  ') or L.startswith('   '): continue
            L = re.sub(r'\s*\((?:[^()]*attribution[^()]*)\)', '', L.strip())
            L = re.sub(r'\s*\(https?://[^()]*\)', '', L)
            if 'CREDITS-MUSIQUES' in L:                                        # musiques fournies par l'utilisateur
                b = os.path.splitext(os.path.basename(L.split(' — ')[0]))[0]
                if b not in fournies: fournies.append(b)
                continue
            if L.startswith('«'):
                pieces = [L]
            else:
                pieces = L.split(' — ', 1)[1].split(' ; ') if ' — ' in L else []
            for pc in pieces:
                if 'fournie par l' in pc:
                    for b in re.findall(r'([a-z0-9_]+)\.mp3', pc):
                        if b not in fournies: fournies.append(b)
                    continue
                if '«' not in pc: continue
                s = _propre(pc)
                k = _cle_titre(s)
                if k in cles: continue
                cles.add(k); res.append(s)
    res.append(_propre(CREDIT.split(' ; ')[0])) if _cle_titre(CREDIT) not in cles else None
    if 'play now' not in cles: res.append('« Play Now » (Anime-esque Intro-Outro Theme) par Cleyton Kauffman (CC0, OpenGameArt)')
    return res, fournies


ALIAS = {'bart (Bart Kelsey)': 'Bart Kelsey', 'AntumDeluge (Jordan Irwin)': 'Jordan Irwin (AntumDeluge)',
         'Still North Media (Ben Jaszczak et Brian Nelson)': 'Still North Media'}


def _nom_auteur(a):
    """(même normalisation que le générique du film 1, scenes/s23_merci.py)"""
    a = a.split(' — ')[0].strip()
    a = ALIAS.get(a, a)
    a = re.sub(r',\s*(publié|adapté|d’après|d\'après)\b.*$', '', a)
    a = re.sub(r'\s*\((?:[^()]*(?:www\.|freesound|Berklee|échantillons|publié|BigSoundBank|avec )[^()]*)\)', '', a).strip()
    a = ALIAS.get(a, a)
    if a.startswith('CGEffex'): a = 'CGEffex / congusbongus'
    return a


def _auteurs(fichiers):
    """{auteur normalisé: classe de licence} des bruitages et voix"""
    brut = {}
    for fn in fichiers:
        cur = None
        for L in _section_lignes(fn, 'BRUITAGES'):
            m = re.match(r'\s+auteur : (.+?) — pack : ', L)
            if m: cur = m.group(1); continue
            m = re.match(r'\s+licence : (.+?)(?: — source : |$)', L)
            if m and cur: brut.setdefault(cur, set()).add(m.group(1)); cur = None
    cat = kit.catalogue_sons()
    for k in SONS:
        e = cat.get(k) or {}
        if e.get('auteur'): brut.setdefault(e['auteur'], set()).add(e.get('licence', ''))
    out = {}
    for a, ls in brut.items():
        n = _nom_auteur(a)
        if 'soundimage' in a.lower() or 'Eric Matyas' in a: n = 'Eric Matyas'
        if 'joseph sardin' in a.lower(): n = 'Joseph Sardin'
        if not n or n == '?': continue
        cl = 'by' if any('BY' in l for l in ls) else ('si' if any('Soundimage' in l for l in ls) else 'cc0')
        if out.get(n) != 'by': out[n] = cl
    return out


ROLES = [('evan2', 'evan', 'le proprio'), ('ink', 'ink', 'le fondateur'), ('ashura', 'ashura', 'staff'), ('luna', 'luna', 'staff'),
         ('erzo', 'erzo', 'ancien staff'), ('hanane', 'hanane', 'la créatrice'), ('sasaki', 'sasaki', 'membre'),
         ('darky', 'darky', 'membre'), ('metallix2', 'metallix', 'le hacker')]
ST = dict(titre=('montb', 120, '#ffffff', 10), sous=('montm', 50, '#ffe9b8', 5), h1=('montb', 72, '#b5f77b', 6),
          h2=('montbold', 46, '#ffd23c', 4), n=('montm', 40, '#ffffff', 4), p=('montm', 32, '#d6dcf2', 3),
          si=('montbold', 46, '#b5f77b', 4))
MAXW = W * 0.84


def _wrap(txt, st):
    fname, size, _, _ = ST[st]
    mots, lignes, cur = txt.split(' '), [], ''
    for m_ in mots:
        c = m_ if not cur else cur + ' ' + m_
        if ui.text_w(c, fname, size) > MAXW and cur: lignes.append(cur); cur = m_
        else: cur = c
    if cur: lignes.append(cur)
    return lignes


def _liste(noms, st):
    fname, size, _, _ = ST[st]
    lignes, cur = [], ''
    for n in noms:
        c = n if not cur else cur + ' · ' + n
        if ui.text_w(c, fname, size) > MAXW and cur: lignes.append(cur); cur = n
        else: cur = c
    if cur: lignes.append(cur)
    return lignes


def generique_rangs():
    """-> [(type, données, hauteur px)] du générique, de haut en bas"""
    fichiers = [f for f in sorted(glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's[0-9][0-9]_credits.txt')))
                if not os.path.basename(f).startswith(NOM)]
    mus, fournies = _musiques(fichiers)
    au = _auteurs(fichiers)
    R = []

    def t(txt, st, gap=0):
        for l in _wrap(txt, st): R.append(('t', (l, st), int(ST[st][1] * 1.45)))
        if gap: R.append(('gap', None, gap))

    def g(n): R.append(('gap', None, n))
    g(int(H * 0.30))
    t('FPE', 'h1'); t('Le Dernier Fondateur', 'titre'); t('Le Grand Raid II', 'sous', 30)
    t('un film en sprites, fait pour le serveur', 'p', int(H * 0.30))
    t('AVEC', 'h1', 30)
    for key, sub, role in ROLES:
        R.append(('cast', (key, sub, role), 250))
    g(20)
    t('et aussi', 'h2'); t('Chann · Itsu · Le Maître · Chronox', 'n'); t('et Alfa, dans nos souvenirs', 'n', int(H * 0.22))
    t('MUSIQUES', 'h1', 16)
    t('Music by Eric Matyas', 'si'); t('www.soundimage.org', 'si', 24)
    for s in mus: t(s, 'n', 8)
    if fournies:
        g(16); t('Musiques fournies par le serveur', 'h2')
        for l in _liste([b.replace('_', ' ') for b in fournies], 'p'): R.append(('t', (l, 'p'), int(ST['p'][1] * 1.45)))
    g(int(H * 0.18))
    t('BRUITAGES ET VOIX', 'h1', 10)
    t('que de vrais enregistrements libres de droits : OpenGameArt.org, BigSoundBank.com, Soundimage.org', 'p', 24)
    by = sorted([a for a, c in au.items() if c == 'by'], key=str.lower)
    cc0 = sorted([a for a, c in au.items() if c == 'cc0'], key=str.lower)
    t('Licences CC-BY 3.0 / 4.0', 'h2')
    for l in _liste(by, 'n'): R.append(('t', (l, 'n'), int(ST['n'][1] * 1.45)))
    g(24); t('Sound effects: Eric Matyas, www.soundimage.org', 'si', 24)
    t('Domaine public (CC0)', 'h2')
    for l in _liste(cc0, 'p'): R.append(('t', (l, 'p'), int(ST['p'][1] * 1.45)))
    g(int(H * 0.18))
    t('PETITES VOIX', 'h1', 10); t('les vrais enregistrements des vidéos du serveur', 'n', int(H * 0.14))
    t('SPRITES', 'h1', 10); t('les planches du pack de l\'utilisateur (rips de fans)', 'n', int(H * 0.14))
    t('POLICES', 'h1', 10); t('SIL Open Font License 1.1', 'h2')
    t('Montserrat (Julieta Ulanovsky et al.) · Anton · Bangers · VT323 · Share Tech Mono', 'n', int(H * 0.14))
    t('DÉCORS ET EFFETS', 'h1', 10); t('peints par le moteur du film', 'n', int(H * 0.30))
    t('Merci au serveur.', 'titre')
    g(int(H * 0.40))
    return R, dict(musiques=mus, fournies=fournies, cc_by=by, cc0=cc0)


_FOND = {}


def _fond():
    if 'f' not in _FOND:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
        c0 = np.array([46, 30, 24], np.float32); c1 = np.array([14, 10, 8], np.float32)      # BGR : brun chaud -> presque noir
        k = np.clip(r / 0.75, 0, 1)[..., None]
        _FOND['f'] = (c0 * (1 - k) + c1 * k).astype(np.uint8)
    return _FOND['f']


def ui_generique(dst, f, p):
    t = p['t']
    dst[:] = _fond()
    al = min(1.0, (t + 1) / 20.0)
    y = H - p['v'] * t
    for typ, dat, h in p['rangs']:
        if y > H + 20: break
        if y + h >= -260:
            if typ == 't':
                txt, st = dat; fname, size, fill, stroke = ST[st]
                m23.texte(dst, txt, W / 2, y + h / 2, fname, size, fill, stroke, '#000000', 'cm', alpha=al, maxw=W * 0.90)
            elif typ == 'cast':
                key, sub, role = dat
                cat = json.load(open(os.path.join(paths.ROOT, 'catalogue', key + '.json'), encoding='utf-8'))
                kp = max(2, int(round(150.0 / max(20, cat.get('hauteur_debout_px', 40)))))
                flip = cat.get('regarde_par_defaut', 'D') != 'D'
                m23.sprite(dst, key, cat['meilleure_pose_dialogue'], W * 0.36, y + h - 40, kp, alpha=al, flip=flip)
                nom, fill, stroke = ui.SUB[sub]
                m23.texte(dst, nom, W * 0.46, y + h * 0.42, 'montm', 64, fill, 7, stroke, 'lm', alpha=al, maxw=W * 0.5)
                m23.texte(dst, role, W * 0.46, y + h * 0.42 + 64, 'montm', 36, '#e6ecff', 4, '#000000', 'lm', alpha=al, maxw=W * 0.5)
        y += h


ui.UI['s40_generique'] = ui_generique


# ================================================================================================ musique composée
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_s40(D):
    m = D.marks; N = D.N
    fl0, fl1, fg = m['livre'], m['noir'], m['fin_carton']
    p = os.path.join(paths.ROOT, 'out', 'film2', 's40_musique_%d_%d_%d_%d.wav' % (fl0, fl1, fg, N))
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's40_musique_*.wav')):
            os.remove(old)
        SR = 48000
        out = np.zeros((int((N + 60) / 30.0 * SR), 2), np.float32)

        def pose(src, j0, db, fi, fo, n=None):
            seg = src[:n].copy() if n else src.copy(); n = len(seg)
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi > 0: k = min(n, int(fi * SR)); g[:k] *= np.linspace(0, 1, k, dtype=np.float32)
            if fo > 0: k = min(n, int(fo * SR)); g[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
            n = min(n, len(out) - j0)
            if n > 0: out[j0:j0 + n] += seg[:n] * g[:n, None]
        A = _decode(MUS_LIVRE)
        t0 = 40 / 30.0                                                  # dès la salle de réunion, douce
        need = (fl1 + 30) / 30.0 - t0
        i0 = int(t0 * SR)
        pose(A, i0, -3.0, 3.0, 0.0 if need > len(A) / SR else 2.5, int(min(need, len(A) / SR) * SR))
        if need > len(A) / SR:                                           # relance à 8 s, fondu enchaîné de 2 s
            B = A[int(8 * SR):]
            j = i0 + len(A) - int(2 * SR)
            rest = need - (len(A) / SR - 2)
            pose(B, j, -3.0, 2.0, 2.5, int(min(rest, len(B) / SR) * SR))
            if len(A) / SR - 2 + len(B) / SR < need:                     # (scène très longue : une 3e fois)
                pose(B, j + len(B) - int(2 * SR), -3.0, 2.0, 2.5, int((need - (len(A) / SR - 4 + len(B) / SR)) * SR))
        G = np.concatenate([_decode(x) for x in MUS_GEN])
        pose(G, int(fg / 30.0 * SR), 0.0, 0.0, 1.5)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.0, cles=[], credit=CREDIT)


def _duree_gen():
    n = 0
    for x in MUS_GEN:
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                            os.path.join(paths.ROOT, x)], capture_output=True, text=True, check=True)
        n += float(r.stdout.strip())
    return n


# ================================================================================================ la scène
def build(duree=260.0):
    SONS.clear()
    D, S = kit.scene(duree, vue='r2:reunion', lumiere='int_jour')
    F = film2.Film(D, 40)
    acts = [F.acteur('Luna', x=-300.0, face=1, d=10.0, pose='neutre_bras_croises'),
            F.acteur('Ink', x=-225.0, face=1, d=-4.0, pose='neutre'),
            F.acteur('Ashura', x=-150.0, face=-1, d=4.0, pose='neutre'),
            F.acteur('Evan', x=-60.0, face=-1, d=0.0, pose='neutre_profil'),
            F.acteur('Hanane', x=30.0, face=1, d=14.0, pose='neutre_poings_sur_hanches'),
            F.acteur('Sasaki', x=95.0, face=-1, d=2.0, pose='neutre_profil'),
            F.acteur('Erzo', x=170.0, face=-1, d=20.0, pose='neutre_3_4_calme'),
            F.acteur('Darky', x=235.0, face=-1, d=30.0, pose='neutre')]
    G_N = int(round(_duree_gen() * FPS))

    def cam_to(n, nom, k=1.0, dx=0.0, dcy=0.0, dhc=0.0):
        c = CAM[nom]
        D.cam.to(n, 'io', cx=c['cx'] + dx, cy=c['cy'] + dcy, z=c['z'] * k, hc_base=c['hc'] + dhc)

    def main():
        # ------------------------------------------------------------------ #0 : la salle de réunion, la caméra s'éloigne
        kit.plan_groupe(D, acts[1], acts[2], acts[3], acts[4], douce=False, label='#0 réunion')
        son(D, 'ambiance/foule/murmure_foule_interieur_01', 0.30, dur=7.0, fi=0.6, fo=1.5)
        son(D, 'ambiance/interieur/piece_calme_appartement_01', 0.25, dur=7.0, fi=0.5, fo=1.5)
        z0 = D.cam.z
        D.cam.to(190, 'io', z=max(2.5, z0 * 0.55), cx=-30.0)
        yield 40
        son(D, 'voix/generique/rire_homme_01', 0.35, at=acts[3])
        acts[1].pose('neutre'); yield 30
        son(D, 'voix/generique/petit_rire_femme_01', 0.30, at=acts[0])
        yield 60
        son(D, 'voix/generique/rire_femme_01', 0.22, at=acts[4])
        yield 60
        D.mark('reunion_fin')
        yield 24                                                   # fondu au noir (après D.run)
        # ------------------------------------------------------------------ #1 : le livre s'ouvre sur une page blanche
        for a in acts: a.visible = False
        decor2.pose(D, 'livre', lumiere='blanche', etat='ferme')
        c = CAM['plongee_fermee']
        D.cam.cut(**c, auto_hc=False)
        D.kit['plan'] = 'large'
        D.mark('livre')
        son(D, 'ambiance/interieur/piece_calme_appartement_02', 0.22, dur=95.0, fi=2.0, fo=3.0)
        yield 30
        LV.ouvre(D, duree=44)
        son(D, 'ambiance/papier/livre_ouvert_01', 0.6)
        cam_to(70, 'plongee')
        yield 56
        # ------------------------------------------------------------------ #2–3 : l'encre s'écrit
        LV.encre(D, 'La dernière page', page='g', taille=12, align='centre', rect=(-214.0, 50.0, -26.0, 110.0))
        e3 = LV.encre(D, F.texte(3), page='d', debut=30, taille=6.0, duree=170)
        cam_to(90, 'page_d', k=0.80, dcy=-2)
        yield 30
        yield from F.L(3, pos='bas', maxw=1500)
        # ------------------------------------------------------------------ #4–5 : Evan seul face à Chronox
        LV.tourne(D, duree=34)
        son(D, 'ambiance/papier/page_tournee_02', 0.5)
        cam_to(40, 'plongee')
        yield 36
        LV.aquarelle(D, 'chronox', page='double', duree=70, cadre=True, graine=4)
        LV.portrait(D, 'evan', x=-90, d=6, hauteur=42, debut=46, duree=32, regarde='D')
        yield 50
        cam_to(150, 'plongee', k=1.35, dx=-40, dcy=4)
        yield from F.L(5, pos='bas', maxw=1500)
        # ------------------------------------------------------------------ #6–7 : les autres le rejoignent
        for k, (cle, x, d) in enumerate((('ink', -122, 18), ('ashura', -60, 16), ('luna', -150, 6), ('erzo', -180, 24),
                                          ('hanane', -32, 4), ('sasaki', -205, 8), ('darky', -150, 36))):
            LV.portrait(D, cle, x=x, d=d, hauteur=38, debut=10 * k, duree=30, regarde='D')
            if k % 2 == 0: son(D, 'ambiance/papier/papier_froisse_01', 0.10, f=D.f + 10 * k)
        cam_to(110, 'plongee', k=1.25, dx=-70, dcy=4)
        yield 70
        yield from F.L(7, pos='bas', maxw=1500)
        # ------------------------------------------------------------------ #8–9 : la reconstruction
        LV.tourne(D, duree=34)
        son(D, 'ambiance/papier/page_tournee_04', 0.5)
        cam_to(40, 'plongee')
        yield 36
        LV.aquarelle(D, 'reconstruction', page='g', duree=60, cadre=True, graine=6)
        LV.aquarelle(D, 'serveur', page='d', debut=30, duree=60, cadre=True, graine=7)
        LV.portrait(D, 'erzo', x=-150, d=8, hauteur=36, debut=40, duree=30, regarde='D')
        LV.portrait(D, 'sasaki', x=-110, d=4, hauteur=30, debut=50, duree=30, regarde='D')
        LV.portrait(D, 'darky', x=-70, d=14, hauteur=40, debut=60, duree=30, regarde='G')
        LV.portrait(D, 'ink', x=80, d=8, hauteur=38, debut=70, duree=30, regarde='D')
        LV.portrait(D, 'luna', x=130, d=6, hauteur=38, debut=78, duree=30, regarde='G')
        LV.portrait(D, 'ashura', x=175, d=10, hauteur=36, debut=86, duree=30, regarde='G')
        cam_to(60, 'page_g', k=0.85)
        yield 60
        D.cam.to(230, 'io', cx=CAM['page_d']['cx'])
        yield from F.L(9, pos='bas', maxw=1500)
        # ------------------------------------------------------------------ #10–13 : les souvenirs de tous, Alfa comprise
        LV.tourne(D, duree=34)
        son(D, 'ambiance/papier/page_tournee_05', 0.5)
        cam_to(40, 'plongee')
        yield 36
        LV.aquarelle(D, 'souvenirs', page='double', duree=70, graine=8)
        # 6 cadres : centres x -140 / 0 / 140, rangées d ≈ 27 et 85 (voir _motif « souvenirs »)
        cad = [(-140, 66), (0, 66), (140, 66), (-140, 8), (0, 8), (140, 8)]
        duo = [(('evan', 'D'), ('ink', 'G')), (('ashura', 'D'), ('luna', 'G')), (('erzo', 'D'), ('hanane', 'G')),
               (('sasaki', 'D'), ('darky', 'G')), (('metallix', 'G'),), None]
        for i, (cx_, dd) in enumerate(cad):
            if duo[i] is None: continue
            for j, (cle, rg) in enumerate(duo[i]):
                off = 0 if len(duo[i]) == 1 else (-17 if j == 0 else 17)
                LV.portrait(D, cle, x=cx_ + off, d=dd + 2, hauteur=30, debut=40 + 8 * i + 4 * j, duree=28, regarde=rg)
        alfa = D.fx('s40_alfa', dur=10 ** 7, layer='under', delay=90, x=140.0, d=12.0, s=24.0)
        e_alfa = LV.encre(D, 'Alfa', page='d', debut=110, taille=5.5, align='centre', rect=(110.0, 2.0, 170.0, 10.0))
        yield 60
        cam_to(130, 'plongee', k=1.30, dx=-110, dcy=6)
        n11 = F.bg(11, pos='bas', maxw=1500)
        yield 130
        D.cam.to(max(60, n11 - 170), 'io', cx=CAM['plongee']['cx'] + 110)
        yield max(10, n11 - 130)
        # #12 : petit rire d'Evan dans sa narration
        son(D, 'voix/generique/rire_homme_01', 0.45)
        yield 26
        cam_to(70, 'plongee', k=1.05)
        yield from F.L(13, pos='bas', maxw=1500)
        # ------------------------------------------------------------------ #14–15 : tous devant l'école ; Evan au milieu, sans aura
        D.stop_fx(alfa, fade=6); LV.efface(D, e_alfa, 6)
        LV.tourne(D, duree=34)
        son(D, 'ambiance/papier/page_tournee_01', 0.5)
        yield 36
        LV.aquarelle(D, 'ecole', page='double', duree=70, cadre=True, graine=9)
        rang = [('darky', -150, 'D'), ('sasaki', -118, 'D'), ('erzo', -88, 'D'), ('ink', -56, 'D'), ('ashura', -28, 'D'),
                ('evan', 24, 'D'), ('luna', 56, 'G'), ('hanane', 88, 'G'), ('metallix', 124, 'G')]
        for k, (cle, x, rg) in enumerate(rang):
            LV.portrait(D, cle, x=x, d=4 + (k % 2) * 5, hauteur=38, debut=50 + 6 * abs(k - 5), duree=30, regarde=rg)
        yield 70
        cam_to(150, 'plongee', k=1.25, dx=20, dcy=2)
        yield 40
        yield from F.L(15, pos='bas', maxw=1500)
        yield 20
        # ------------------------------------------------------------------ #16–17 : les dernières phrases s'écrivent
        LV.tourne(D, duree=34)
        son(D, 'ambiance/papier/page_tournee_03', 0.5)
        cam_to(40, 'plongee')
        yield 36
        LV.encre(D, F.texte(17), page='d', taille=10, align='centre', rect=(30.0, 30.0, 210.0, 100.0), duree=60)
        cam_to(80, 'page_d', k=0.85)
        yield 30
        yield from F.L(17, pos='bas', maxw=1500)
        yield 20
        # ------------------------------------------------------------------ #18–19 : une page se tourne
        cam_to(40, 'plongee')
        LV.tourne(D, duree=34)
        son(D, 'ambiance/papier/page_tournee_02', 0.55)
        yield 36
        LV.encre(D, F.texte(19), page='d', taille=8, align='centre', rect=(30.0, 20.0, 210.0, 110.0), duree=110)
        LV.aquarelle(D, 'ciel', page='g', duree=60, cadre=True, graine=10)
        cam_to(90, 'page_d', k=0.85)
        yield 30
        yield from F.L(19, pos='bas', maxw=1500)
        yield 40
        # ------------------------------------------------------------------ #20 : le livre se ferme
        cf = CAM['plongee_fermee']
        LV.ferme(D, duree=44)
        son(D, 'ambiance/papier/livre_ferme_01', 0.6, f=D.f + 40)
        D.cam.to(70, 'io', cx=cf['cx'], cy=cf['cy'], z=cf['z'], hc_base=cf['hc'])
        yield 72
        D.cam.to(80, 'lin', z=cf['z'] * 0.9)
        yield 60
        D.mark('livre_fin')
        yield 24
        # ------------------------------------------------------------------ #21 : écran noir
        D.bg = dict(kind='void', top='#000000'); D.post = dict(bloom=False, vignette=0.0)
        D.mark('noir')
        yield 45
        # ------------------------------------------------------------------ #22 : FIN
        D.mark('fin_carton')
        n_fin = 120
        D.ui('big_text', n_fin, text=F.texte(22), y=H * 0.5, size=170, font='montb', mode='fade', fill='#ffffff', stroke=9,
             fin=14, fout=16)
        yield n_fin
        # ------------------------------------------------------------------ #23 : le générique défile
        R, info = generique_rangs()
        n_gen = max(60 * FPS - n_fin, G_N - n_fin + 15)
        tot = sum(h for _, _, h in R)
        v = (tot + H * 0.0) / float(n_gen - 10)
        D.ui('s40_generique', n_gen, rangs=R, v=v)
        D.kit['tl']['generique'] = dict(debut_image=D.f, images=n_gen, vitesse_px_image=round(v, 3), **info)
        D.mark('generique')
        yield n_gen
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())

    def fondu(a0, a1, sens):
        for i in range(max(0, a0), min(len(D.frames), a1)):
            u = (i - a0 + 0.5) / max(1, a1 - a0)
            a = (1 - u) if sens < 0 else u
            fr = D.frames[i]; fr['post'] = dict(fr['post']); fr['post']['fade'] = ('#000000', min(1.0, max(0.0, a)))
    m = D.marks
    if 'reunion_fin' in m and 'livre' in m:
        fondu(m['reunion_fin'], m['livre'], +1); fondu(m['livre'], m['livre'] + 30, -1)
    if 'livre_fin' in m and 'noir' in m: fondu(m['livre_fin'], m['noir'], +1)
    if all(k in m for k in ('livre', 'noir', 'fin_carton', 'fin')): musique_s40(D)
    D.kit['s40'] = dict(m)
    return D


def build_juste():
    D = build(330.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s40 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 2) / 30.0)
    print('  [s40] repères (images) :', D.kit['s40'], '| durée', round(D.N / 30.0, 1), 's')
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(0, 30))
