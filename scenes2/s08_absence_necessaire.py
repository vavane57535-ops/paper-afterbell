"""s08 « Une absence nécessaire » (film 2, acte II) — battements #0 à #24. Scène de DIALOGUE.

Le lendemain, la nuit, sur le toit de l'école (décor `cour`, état `toit`, lumière `nuit` : la suite directe du toit de s07).
Le staff est réuni autour d'Evan (Ink, Luna, Ashura, Erzo, Chann) ; son sac de voyage est posé à ses pieds.
#1–7 annonce (gros plans, portraits r103 d'Evan) ; #8 Evan tend la main vers Ink : une petite lumière dorée passe de sa main
à Ink + carton d'interface discret « Gestion principale » ; #9 (deux plans : le groupe, puis Chann quand il la nomme) ;
#12 Erzo « croise les bras » (la planche n'a pas de bras croisés : pose blasée, gants repliés devant le torse) ; #16–18
Ashura désigne Erzo, coupe sèche sur « Hein ? » ; #19 sourire bref puis Evan ramasse son sac (anim « tend_la_main_ramasse »,
sac en bandoulière dessiné ici) ; #22 le gag : tout le monde le fixe (silence, musique coupée net, un grillon) ;
#24 un portail Discord (effet « s08_portail » dessiné ici) s'ouvre derrière lui, il le traverse, Ink le regarde se refermer.
Musique : 07_flashback_nostalgique/going_different_ways.mp3 (montage fait ici : A sous les répliques, coupée au gag, B pour
le départ, calée pour que la fin naturelle du morceau tombe sur la fin de la scène).

  python3 -I scenes2/s08_absence_necessaire.py build | png [images…] | (rien) -> out/film2/s08.mp4
"""
import os, sys, math, glob, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, ui, gfx, paths
from engine import fx2 as X2
from engine.fx import fx
from engine.gfx import W, H, hexc

NOM = 's08'
MP3 = 'assets/music/libres/07_flashback_nostalgique/going_different_ways.mp3'
CREDIT = ("« Going Different Ways » by Eric Matyas www.soundimage.org — Soundimage International Public License (attribution "
          "obligatoire DANS la vidéo, carton de fin) — fichier %s, monté pour s08 (%s)")
# le toit (zone ±1400, garde-corps d = 330, édicule x −620..−420) : Evan face au staff, le portail s'ouvre dans son dos
XE, XI, XL, XA, XR, XC = 200.0, 140.0, 100.0, 62.0, 22.0, -18.0
DI, DL, DA, DR, DC = 6.0, -10.0, 14.0, -4.0, 10.0
XS = 232.0                     # le sac d'Evan, posé par terre
XP = 340.0                     # le portail
PORTAIL_COL = '#5865f2'        # bleu Discord


# ================================================================================================ effets dessinés ici
def _bgr(c): return np.array(hexc(c), np.float32)


BLEU_D = _bgr(PORTAIL_COL)
CYAN_P = _bgr('#8fe9ff')
FOND_P = hexc('#0c0832')


def _ouverture(age, p):
    """-> (k ouverture 0..1, hauteur relative, éclat final 0..1)"""
    ouvre = float(p.get('ouvre', 26)); fa = float(p.get('ferme_a', 1e9)); fe = float(p.get('ferme', 20))
    if age < ouvre: k = 1 - (1 - age / ouvre) ** 3
    elif age < fa: k = 1.0
    else: k = max(0.0, 1 - ((age - fa) / fe) ** 1.6)
    hy = 0.30 + 0.70 * min(1.0, age / max(1.0, ouvre * 0.45))
    if age >= fa: hy *= 0.45 + 0.55 * k
    u = (age - fa - fe + 2.0) / 10.0
    ecl = max(0.0, 1 - abs(u - 0.15) / 0.85) if -0.2 < u < 1.0 else 0.0
    return k, hy, ecl


@fx('s08_portail')
def _portail(dst, cam, age, dur, seed, p):
    """PORTAIL DISCORD debout sur le sol : ellipse verticale, tourbillon sombre traversé de bras de lumière bleu Discord,
    anneau lumineux, aspiration de l'image, flaque de lumière au sol, poussières aspirées. p : x, h (hauteur monde, 52),
    l (demi-largeur, 17), ouvre (images), ferme_a (âge où il se referme), ferme (images), mode 'plein' | 'anneau'
    (copie de devant : seulement l'anneau et les bras, pour un perso qui passe dedans), a (opacité)"""
    age = float(age)
    k, hy, ecl = _ouverture(age, p)
    al = float(p.get('a', 1.0))
    z = cam.z
    hh = float(p.get('h', 52.0)); ll = float(p.get('l', 17.0)); x = float(p['x'])
    cx, cy = cam.w2s(x, 2.0 + hh / 2)
    ry = hh / 2 * z * hy
    rx = ll * z * k
    mode = p.get('mode', 'plein')
    mix = BLEU_D * 0.55 + CYAN_P * 0.45
    if mode == 'plein' and k > 0.02:
        X2._refr_pinch(dst, cx, cy, max(rx, ry) * 1.2, 9.0 * k * al * (z / 5.0) ** 0.5)
        X2._sglow(dst, cx, cy, rx * 2.3 + 7 * z, ry * 1.35, BLEU_D, 0.42 * k * al, p=1.6)
        gx, gy = cam.w2s(x, 0.0)
        X2._sglow(dst, gx, gy, ll * z * 3.4, ll * z * 0.6, BLEU_D, 0.55 * k * al, p=1.6)
        a = np.linspace(0, 2 * math.pi, 72, endpoint=False)
        pts = np.stack([cx + np.cos(a) * rx, cy + np.sin(a) * ry], 1).astype(np.float32)
        gfx.fill_poly(dst, pts, FOND_P, 0.86 * min(1.0, k * 1.3) * al)
    if k > 0.02 and rx > 1.0:
        segs = []
        r_ = np.linspace(0.97, 0.06, 28)
        for i in range(6):
            ang = i * 2 * math.pi / 6 - age * 0.10 + r_ * 4.4
            segs.append(np.stack([cx + np.cos(ang) * rx * r_, cy + np.sin(ang) * ry * r_], 1))
        fa_ = 0.55 if mode == 'plein' else 0.35
        gfx.line_mask_draw(dst, segs, tuple(float(v) for v in BLEU_D), width=max(1.5, z * 0.9), alpha=fa_ * k * al, blur=max(1.0, z * 0.5))
        gfx.line_mask_draw(dst, segs, tuple(float(v) for v in CYAN_P), width=max(1.0, z * 0.28), alpha=fa_ * 0.6 * k * al, blur=0.6)
        if mode == 'plein':
            X2._sglow(dst, cx, cy, rx * 0.75, ry * 0.62, mix, 0.5 * k * al, p=1.8)
            X2._sglow(dst, cx, cy, rx * 0.2, ry * 0.18, X2.BLANC, 0.55 * k * al, p=1.6)
            r = gfx.rng(seed)                                       # poussières de lumière aspirées en spirale
            A = r.random((22, 3))
            st = []
            for i in range(22):
                u = (age / (40.0 + 30.0 * A[i, 2]) + A[i, 0]) % 1.0
                rr = 1.65 - 1.55 * u
                an = A[i, 1] * 6.283 - age * 0.06 + (1 - rr) * 2.2
                p0 = (cx + math.cos(an) * rx * rr, cy + math.sin(an) * ry * rr)
                an2 = an + 0.18
                p1 = (cx + math.cos(an2) * rx * (rr + 0.08), cy + math.sin(an2) * ry * (rr + 0.08))
                st.append(np.array([p0, p1], np.float32))
            gfx.line_mask_draw(dst, st, tuple(float(v) for v in CYAN_P), width=max(1.0, z * 0.32), alpha=0.7 * k * al, blur=0.5)
        X2._ring_light(dst, cx, cy, rx, max(2.0, z * 1.1), ry / max(1.0, rx), mix, k * al * (1.0 if mode == 'plein' else 0.6))
    if mode == 'plein':
        fente = (1 - k) if age < float(p.get('ferme_a', 1e9)) else (1 - k) * (1.0 if k > 0.01 else 0.0)
        if fente > 0.02 and age < float(p.get('ferme_a', 1e9)) + float(p.get('ferme', 20)):
            X2._sglow(dst, cx, cy, max(2.0, z * 0.7), ry * 1.08, CYAN_P, 0.9 * fente * al, p=1.2)
            X2._sglow(dst, cx, cy, max(1.2, z * 0.25), ry * 1.02, X2.BLANC, 0.9 * fente * al, p=1.0)
        if ecl > 0.01:
            X2._sglow(dst, cx, cy, hh * z * 0.9, hh * z * 0.9, mix, 0.65 * ecl * al, p=2.0)
            X2._sglow(dst, cx, cy, hh * z * 0.25, hh * z * 0.25, X2.BLANC, 0.8 * ecl * al, p=1.6)
            gx, gy = cam.w2s(x, 0.0)
            X2._ring_light(dst, gx, gy, ll * z * (1.0 + 4.0 * (1 - ecl)), max(2.0, z * 0.6), 0.26, mix, 0.8 * ecl * al)


@fx('s08_sac')
def _sac(dst, cam, age, dur, seed, p):
    """sac de voyage d'Evan (polochon bleu nuit, bande rouge, poignées) ; p : x, y (bas du sac), face, a (opacité),
    epaule (x, y) monde : bandoulière jusqu'à l'épaule"""
    al = float(p.get('a', 1.0))
    if al <= 0.02: return
    x, y = float(p['x']), float(p.get('y', 0.0))
    w, h = 11.0, 6.0
    X0, Y1 = cam.w2s(x - w / 2, y)
    X1, Y0 = cam.w2s(x + w / 2, y + h)
    z = cam.z
    ol = max(1.0, 0.9 * z)
    ep = p.get('epaule')
    if ep:                                                       # bandoulière (derrière le sac, devant le perso)
        sx, sy = cam.w2s(*ep)
        ax, ay = cam.w2s(x + 0.30 * w * float(p.get('face', 1)), y + h * 0.92)
        gfx.line_mask_draw(dst, [np.array([(sx, sy), (ax, ay)], np.float32)], (18, 14, 12), width=max(2.0, 1.9 * z), alpha=al,
                           blur=0.0, additive=False)
        gfx.line_mask_draw(dst, [np.array([(sx, sy), (ax, ay)], np.float32)], (44, 40, 52), width=max(1.0, 0.9 * z), alpha=al,
                           blur=0.0, additive=False)
    r = (Y1 - Y0) * 0.45
    ui.fill_poly(dst, ui.rrect(X0 - ol, Y0 - ol, X1 + ol, Y1 + ol, r + ol), (14, 12, 10), al)
    ui.fill_poly(dst, ui.rrect(X0, Y0, X1, Y1, r), hexc('#283a62'), al)
    ui.fill_poly(dst, ui.rrect(X0 + 0.4 * z, Y0 + 0.3 * z, X1 - 0.4 * z, Y0 + (Y1 - Y0) * 0.38, r * 0.6), hexc('#3d5688'), al)
    ui.fill_poly(dst, ui.rrect(X0, Y0 + (Y1 - Y0) * 0.78, X1, Y1, r * 0.4), hexc('#1a2440'), al * 0.9)
    bx0, bx1 = X0 + (X1 - X0) * 0.40, X0 + (X1 - X0) * 0.56                         # bande rouge
    ui.fill_poly(dst, np.array([(bx0, Y0 + 0.2 * z), (bx1, Y0 + 0.2 * z), (bx1, Y1 - 0.2 * z), (bx0, Y1 - 0.2 * z)], np.float32),
                 hexc('#b8262c'), al)
    gfx.line_mask_draw(dst, [np.array([(X0 + 1.2 * z, Y0 + 1.0 * z), (X1 - 1.2 * z, Y0 + 1.0 * z)], np.float32)], (150, 160, 175),
                       width=max(1.0, 0.35 * z), alpha=al * 0.8, blur=0.0, additive=False)              # fermeture éclair
    if not ep:                                                   # posé : les poignées retombent sur le dessus
        hx0, hx1 = X0 + (X1 - X0) * 0.30, X0 + (X1 - X0) * 0.66
        arc = np.array([(hx0 + (hx1 - hx0) * t, Y0 - (Y1 - Y0) * 0.28 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)], np.float32)
        gfx.line_mask_draw(dst, [arc], (14, 12, 10), width=max(2.0, 1.5 * z), alpha=al, blur=0.0, additive=False)
        gfx.line_mask_draw(dst, [arc], (52, 40, 30), width=max(1.0, 0.6 * z), alpha=al, blur=0.0, additive=False)


# F.L garde `maxw` pour découper les cartons sans le transmettre au sous-titre : `largeur` le transmet (bloc de côté étroit
# des gros plans portrait d'Evan, dans l'air devant son regard), comme s07
_replique0 = kit.replique


def _replique_s08(D, perso, texte, *a, largeur=None, **k):
    if largeur is not None and k.get('maxw') is None: k['maxw'] = largeur
    return _replique0(D, perso, texte, *a, **k)


kit.replique = _replique_s08


# ================================================================================================ musique montée
def musique_montee(segs, n_images):
    """wav 48 kHz stéréo : morceaux (début dans la scène (s), début dans le morceau (s), longueur (s), fondu d'entrée,
    fondu de sortie) ; fondus à puissance constante (raccords en fondu enchaîné sans creux)"""
    d = os.path.join(paths.ROOT, 'work', 's08'); os.makedirs(d, exist_ok=True)
    cle = '_'.join('%.2f-%.2f-%.2f' % (t0, s0, ln) for t0, s0, ln, _, _ in segs)
    nom = 'going_s08_' + hashlib.md5(('%s|%d' % (cle, n_images)).encode()).hexdigest()[:8]
    p = os.path.join(d, nom + '.wav')
    if not os.path.exists(p):
        import librosa, soundfile
        for old in glob.glob(os.path.join(d, 'going_s08_*.wav')) + glob.glob(os.path.join(kit.WORK, 'musique', 'going_s08_*_48k.wav')):
            os.remove(old)
        y, sr = librosa.load(os.path.join(paths.ROOT, MP3), sr=48000, mono=False)
        if y.ndim == 1: y = np.stack([y, y])
        out = np.zeros((2, int((n_images / 30.0 + 2.0) * sr)), np.float32)
        for t0, s0, ln, fi, fo in segs:
            a = int(s0 * sr); b = min(y.shape[1], int((s0 + ln) * sr))
            if b <= a: continue
            seg = y[:, a:b].copy(); n = seg.shape[1]
            env = np.ones(n, np.float32)
            if fi > 0: m = min(n, int(fi * sr)); env[:m] = np.sin(np.linspace(0, 1, m) * np.pi / 2)
            if fo > 0: m = min(n, int(fo * sr)); env[n - m:] *= np.cos(np.linspace(0, 1, m) * np.pi / 2)
            o = int(t0 * sr)
            m = min(n, out.shape[1] - o)
            if m > 0: out[:, o:o + m] += seg[:, :m] * env[:m]
        soundfile.write(p, out.T, sr, subtype='FLOAT')
    return p


# raccord mesuré dans le morceau (chroma, sur les temps) : 31,32 s -> 8,57 s (même harmonie, 22,76 s en arrière)
SAUT, RETOUR, XF = 31.32, 8.57, 1.2


def morceaux_a(t0, la, fi=1.5, fo=0.12):
    """musique A de t0 (s) pendant la (s) sans jamais atteindre la fin du morceau : boucle sur le raccord SAUT -> RETOUR"""
    out, src, t, reste = [], 0.0, t0, la
    while True:
        if src + reste <= SAUT + XF / 2:
            out.append((t, src, reste, fi if not out else XF, fo)); return out
        ln = SAUT + XF / 2 - src
        out.append((t, src, ln, fi if not out else XF, XF))
        t += ln - XF; reste -= ln - XF; src = RETOUR - XF / 2


# ================================================================================================ la scène
def build(duree=110.0, final=False):
    D, S = kit.scene(duree, vue='r2:cour:toit', lumiere='nuit')
    F = film2.Film(D, 8)
    E = F.acteur('Evan', x=XE, face=-1, pose='neutre_profil')
    I = F.acteur('Ink', x=XI, face=1, d=DI, pose='neutre')
    L = F.acteur('Luna', x=XL, face=1, d=DL, pose='neutre_bras_croises')
    A = F.acteur('Ashura', x=XA, face=1, d=DA, pose='neutre')
    R = F.acteur('Erzo', x=XR, face=1, d=DR, pose='neutre_3_4_bras_le_long')
    C = F.acteur('Chann', x=XC, face=1, d=DC, pose='neutre')
    E.sh.add_anim('s08_ramasse', ['r70_0', 'r70_1', 'r70_2', 'r70_3'], fps=8)
    E.sh.add_anim('s08_se_releve', ['r70_3', 'r70_2', 'r70_1', 'r70_0'], fps=9)
    TOUS = (E, I, L, A, R, C)
    st = dict(caches=[], portrait=False, porte=False, base='neutre_profil')
    sac = D.fx('s08_sac', 100000, 'under', x=XS, y=0.0, face=-1); sac['keep'] = True     # derrière Evan quand il le porte

    # ---------------------------------------------------------------------------------------- cadrages
    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible:
                a.visible = False; st['caches'].append(a)

    def retablir():
        """sortie d'un gros plan portrait : Evan reprend sa taille normale, le sac réapparaît"""
        if st['portrait']:
            E.pose(st['base']); st['portrait'] = False
            if not st['porte']: D.fx_set(sac, a=1.0)

    def gros(a, taille=0.8, duree=None, pousse=1.03, cote='auto', seul_=False, tete=0.11, label=None):
        """gros plan cadré sur l'image AFFICHÉE (portrait r103 compris) : taille = part de la hauteur d'image"""
        if a is not E or not st['portrait']: retablir()
        kit._annule_triche(D); tous()
        h = kit.hauteur_debout(a)
        top = kit.bbox(a)[3]; hp = max(6.0, top - a.y)
        z = taille * H / hp
        if seul_: seul(a)
        else: seul(*[b for b in TOUS if b.d >= a.d - 2.0])         # pas de voisin coupé en amorce devant lui
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - top) * z / H, hc=a.y + 0.8 * hp, cote=cote, duree=duree, pousse=pousse,
                             label=label)

    def portrait(nom, face=-1, taille=0.95, duree=None, pousse=1.035, label=None, tete=0.05, cote=None):
        """gros plan d'Evan avec son grand portrait (r103), poussé sur le côté ; le sac et les autres sortent du cadre"""
        E.face = face; E.pose(nom); st['portrait'] = True
        D.fx_set(sac, a=0.0)
        return gros(E, taille=taille, duree=duree, pousse=pousse, seul_=True, tete=tete,
                    cote=cote if cote is not None else (0.22 if face > 0 else 0.78), label=label)

    def cote_texte(face):
        """sous-titre d'Evan en gros plan portrait : bloc étroit devant son regard (pas sur son corps bleu)"""
        return dict(x=W * (0.31 if face < 0 else 0.69), size=96, maxw=960, largeur=960)

    def groupe(*acts, duree=None, pousse=1.025, label=None, marge=0.12):
        retablir(); kit._annule_triche(D); tous()
        return kit.plan_groupe(D, *acts, duree=duree, pousse=pousse, label=label, marge=marge)

    def large(cx, z, duree=None, pousse=1.03, label=None, pieds=0.8, hc=40.0):
        retablir(); kit._annule_triche(D); tous()
        return kit.plan_large(D, cx, z=z, pieds=pieds, hc=hc, duree=duree, pousse=pousse, label=label)

    def deux(a, b, duree=None, pousse=1.03, label=None, remplir=0.8):
        retablir(); kit._annule_triche(D); tous()
        return kit.plan_a_deux(D, a, b, duree=duree, pousse=pousse, label=label, remplir=remplir)

    def champ(parle, ecoute, taille=0.9, duree=None):
        retablir(); kit._annule_triche(D); tous()
        return kit.champ(D, parle, ecoute, z=taille * H / kit.hauteur_debout(parle), duree=duree)

    def dit(i, a, pose=None, apres=None, taille=0.8, duree=None, face=None, attente=4, pousse=1.03, **kw):
        """gros plan sur a dans `pose` (tenue), réplique #i, puis `apres`"""
        if face is not None: a.face = face
        if pose: a.pose(pose)
        gros(a, taille=taille, duree=duree, pousse=pousse)
        if attente: yield attente
        yield from F.L(i, **kw)
        if apres: a.pose(apres)

    def dit_evan(i, nom, face=-1, duree=None, attente=4, **kw):
        portrait(nom, face, duree=duree)
        if attente: yield attente
        yield from F.L(i, **dict(cote_texte(face), **kw))

    # ---------------------------------------------------------------------------------------- sons, sac, gestes
    def ambiance():
        while True:
            kit.sfx(D, 'ambiance/nuit/nuit_insectes_vent_01', 0.40, dur=25.0, fi=2.0, fo=2.0)
            kit.sfx(D, 'ambiance/ville/ville_nuit_paris_01', 0.13, dur=25.0, fi=2.0, fo=2.0)
            kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.12, dur=25.0, fi=2.5, fo=2.5)
            yield 23 * 30

    def pas(n, vol=0.22, tous_les=12):
        def g():
            for k in range(max(1, n // tous_les)):
                kit.sfx(D, 'combat/pas/pas_baskets_0%d' % (1 + k % 4), vol)
                yield tous_les
        return D.go(g())

    def marche(a, x1, vitesse=1.35, vol=0.22):
        dur = max(6, int(abs(x1 - a.x) / vitesse))
        a.face = 1 if x1 >= a.x else -1
        a.play('marche', loop='loop')
        pas(dur, vol)
        yield from D.move(a, x=x1, dur=dur, e='lin')
        return dur

    def plus_tard(n, fn):
        def g():
            yield n
            fn()
        return D.go(g())

    def suit_sac():
        """le sac en bandoulière suit Evan (côté dos, à la hanche) ; caché en gros plan portrait"""
        while st['porte']:
            if st['portrait'] or not E.visible: D.fx_set(sac, a=0.0)
            else:
                bob = 0.5 * abs(math.sin(D.f * math.pi / 12.0)) if E.anim == 'marche' else 0.0
                D.fx_set(sac, x=E.x - E.face * 6.5, y=7.5 + bob, face=-E.face, a=E.alpha,
                         epaule=(E.x - E.face * 0.5, 23.5 + bob))
            yield 1

    def lumiere_or():
        """#8 : une petite lumière dorée passe de la main tendue d'Evan à Ink"""
        x0, x1 = E.x - 13.0, I.x + 3.0
        D.fx('r_lueur', 26, 'over', x=[(0, x0), (22, x1)], y=[(0, 18.0), (11, 22.0), (22, 17.0)], r=6.0, couleur='or', sol=False,
             coeur=True, intensite=0.95, fadein=3, fadeout=5)
        D.fx('r_lueur', 80, 'over', delay=20, x=I.x, y=17.0, r=22.0, couleur='or', sol=False, intensite=0.45, fadein=4, fadeout=40)
        decor2.lumiere(D, (x0 + x1) / 2, 18.0, '#ffc860', 0.5, 60.0, 30)
        plus_tard(20, lambda: decor2.lumiere(D, I.x, 17.0, '#ffc860', 0.6, 55.0, 60))
        kit.sfx(D, 'puissance/teleportation/magie_scintille_03', 0.30)
        plus_tard(20, lambda: kit.sfx(D, 'tech/notifications/ding_instrument_01', 0.40))

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        D.go(ambiance(), 'real')
        # ======================================================== #0 : le lendemain, le staff réuni sur le toit, la nuit
        large(70.0, z=2.4, duree=170, pousse=1.12, label='le toit, la nuit', pieds=0.82, hc=46.0)
        F.info('', F.texte(0).split(',')[0], style='neutre', pos='hg', dur=100)          # « Le lendemain »
        yield 132
        groupe(C, R, A, L, I, E, duree=100, pousse=1.04, label='le staff autour d\'Evan')
        yield 70
        D.mark('mus')
        # ======================================================== #1–7 : l'annonce
        yield from dit_evan(1, 'portrait_serieux', duree=100)
        yield from dit(2, L, 'surprise_de_face', apres='neutre_bras_croises', taille=0.78, duree=70)
        yield from dit_evan(3, 'portrait_explique', duree=120)
        yield from dit(4, A, 'bras_croises', taille=0.8, duree=90)
        E.face = -1
        gros(E, taille=0.72, duree=80, label='Apparemment')
        yield 4
        yield from F.L(5, geste='haussement_epaules', fps=6, apres=st['base'])
        yield 6
        I.pose('neutre')
        champ(I, E, taille=0.85, duree=90)
        yield 4
        yield from F.L(6)
        yield from dit_evan(7, 'portrait_poing_serre', duree=110)
        yield 8
        # ======================================================== #8 : Evan donne la gestion principale à Ink
        E.pose(st['base']); E.face = -1
        deux(I, E, duree=170, pousse=1.04, label='la gestion principale à Ink')
        D.mark('m8')
        yield 14
        E.pose('tend_la_main')
        yield 8
        lumiere_or()
        yield 20
        I.pose('mains_ouvertes')
        F.info('Gestion principale', 'Ink (temporairement)', style='role', pos='hd', dur=92)   # disparu avant le sous-titre du #9
        yield 50
        I.pose('yeux_fermes')
        yield 22
        I.pose('neutre'); E.pose(st['base'])
        yield 26
        # ======================================================== #9 : consignes (le groupe, puis Chann quand il la nomme)
        b = F.bat(9)
        cs = film2.cartons(ui.SUB['evan'][0], b['x'], None)
        ds = [film2.duree_carton(c, k == 0) + int(kit.PAUSE_DIALOGUE) for k, c in enumerate(cs)]
        groupe(C, R, A, L, I, E, duree=ds[0] + 10, pousse=1.03, label='consignes')

        def plans_9():
            if len(ds) > 1:
                yield ds[0] - 1
                C.face = 1
                gros(C, taille=0.75, duree=sum(ds[1:]) + 20, label='Chann, notre projet')
        D.go(plans_9())
        yield 1
        yield from F.L(9, geste='leve_l_index_explique', fps=7, apres=st['base'])
        yield from dit(10, C, 'main_tendue', apres='triste', taille=0.75, duree=200, attente=2)
        yield from dit_evan(11, 'portrait_bras_croises', duree=100)
        yield 6
        # ======================================================== #12–13 : Erzo croise les bras
        R.pose('neutre_3_4_bras_le_long')
        gros(R, taille=0.8, duree=140, label='Erzo')
        yield 14
        R.pose('blase_yeux_mi_clos')
        kit.sfx(D, 'combat/whoosh/whoosh_tres_court_01', 0.12)
        yield 20
        yield from F.L(13)
        # ======================================================== #14–18 : l'enquête d'Ashura ; « Erzo vient avec moi. »
        yield from dit(14, A, 'explique_main_tendue', apres='bras_croises', taille=0.8, duree=150)
        yield from dit_evan(15, 'portrait_face_mains', duree=70)
        A.face = -1; A.pose('pointe_du_doigt')
        deux(R, A, duree=90, pousse=1.04, label='Ashura désigne Erzo')
        yield 6
        yield from F.L(16)
        yield from dit(17, R, 'explique_bras_ouverts', taille=0.82, duree=60, attente=0, pousse=1.05)  # coupe sèche
        yield from dit(18, A, 'neutre_tete_haute', taille=0.8, duree=70, attente=2)
        yield 10
        # ======================================================== #19 : sourire bref, il prend ses affaires
        portrait('portrait_neutre_sourire', -1, duree=56, pousse=1.04, label='sourire bref')
        yield 50
        retablir()
        large(XE + 20.0, z=8.0, duree=150, pousse=1.04, label='il prend ses affaires', pieds=0.78, hc=24.0)
        yield 8
        yield from marche(E, XS - 11.0, vitesse=1.1)
        E.play('s08_ramasse', loop='once')
        yield 15
        st['porte'] = True
        D.go(suit_sac())
        kit.sfx(D, 'combat/pas/pieds_traines_02', 0.25)
        yield 4
        E.play('s08_se_releve', loop='once')
        yield 12
        E.face = -1; E.pose(st['base'])
        yield 20
        # ======================================================== #20–21
        L.face = 1
        yield from dit(20, L, 'index_leve', apres='neutre_bras_croises', taille=0.78, duree=100)
        yield from dit_evan(21, 'portrait_yeux_fermes', duree=110)
        yield 4
        # ======================================================== #22 : tout le monde le fixe (silence, un grillon)
        L.pose('bras_croises_face_blasee'); I.pose('blase'); A.face = 1; A.pose('bras_croises'); R.face = 1
        R.pose('blase_yeux_mi_clos'); C.pose('neutre')
        groupe(C, R, A, L, I, E, duree=96, pousse=1.05, label='tout le monde le fixe')
        D.mark('g22')
        kit.sfx(D, 'ambiance/nuit/grillon_seul_01', 0.55, dur=4.0, fi=0.15, fo=1.0)
        yield 84
        E.pose('nerveux')
        gros(E, taille=0.72, duree=110, label='Evan gêné')
        yield 26
        # ======================================================== #23
        yield from F.L(23, geste='bras_croises', fps=8, apres='bras_croises')
        yield 6
        # ======================================================== #24 : le portail ; Ink le regarde se refermer
        N_A, N_B, N_C, N_D, N_E, FE = 56, 0, 44, 34, 30, 22
        n_b = int(abs((XP - 16.0) - XE) / 1.35)
        tot = N_A + n_b + N_C + N_D + N_E + FE + 6
        large(XE + 15.0, z=3.8, duree=N_A + n_b + 10, pousse=1.03, label='le portail s\'ouvre', pieds=0.8, hc=34.0)
        D.mark('portail')
        po = D.fx('s08_portail', 100000, 'under', x=XP, h=52.0, l=17.0, ouvre=30); po['keep'] = True
        decor2.lumiere(D, XP, 26.0, PORTAIL_COL, 0.95, 150.0, tot)
        kit.sfx(D, 'puissance/charge/aura_01', 0.30, dur=tot / 30.0 + 0.5, fi=0.6, fo=1.0)
        kit.sfx(D, 'puissance/teleportation/magie_resonance_01', 0.40, fo=3.0)
        kit.sfx(D, 'puissance/vent/rafale_02', 0.26)
        D.cam.shake(1.5, 10)
        yield 14
        for a in (L, I, A, R, C): a.face = 1
        L.pose('neutre_bras_croises'); I.pose('neutre'); A.pose('neutre'); R.pose('neutre_3_4_bras_le_long'); C.pose('surprise')
        yield 10
        E.face = 1; E.pose(st['base'])
        yield N_A - 24
        D.cam.to(n_b, 'io', cx=XP - 40.0)
        D.go(marche(I, XI + 35.0, vitesse=0.9, vol=0.12))
        plus_tard(int(abs(35.0 / 0.9)), lambda: I.pose('neutre'))
        yield from marche(E, XP - 16.0)
        E.pose('regarde_par_dessus_epaule')
        gros(E, taille=0.7, duree=N_C + 6, pousse=1.03, label='un dernier regard')
        yield N_C
        # il entre dans le portail
        E.pose(st['base'])
        large(XP - 8.0, z=8.5, duree=N_D + 10, pousse=1.05, label='il traverse le portail', pieds=0.8, hc=26.0)
        yield 4
        E.play('marche', loop='loop')
        pas(14, 0.2)
        yield from D.move(E, x=XP - 3.0, dur=12, e='lin')
        ann = D.fx('s08_portail', 30, 'over', x=XP, h=52.0, l=17.0, ouvre=1, mode='anneau', a=0.8)
        kit.sfx(D, 'puissance/teleportation/teleport_whoosh_01', 0.55)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_01', 0.35)
        D.fx('r_lueur', 22, 'over', x=XP, y=26.0, r=34.0, couleur=PORTAIL_COL, sol=False, coeur=True, intensite=0.9, fadein=3, fadeout=14)
        E.pose(st['base'])
        for k in range(1, 11):
            E.white = min(1.0, k / 5.0); E.alpha = max(0.0, 1.0 - k / 10.0)
            yield 1
        E.visible = False; E.white = 0.0; E.alpha = 1.0
        st['porte'] = False; D.fx_set(sac, a=0.0)
        yield N_D - 26
        # par-dessus l'épaule d'Ink : le portail se referme
        kit._annule_triche(D); tous()
        D.kit['triche'][I] = (I.x, I.d)
        I.x = XP - 62.0; I.d = -140.0; I.px = I.x; I.face = 1; I.pose('trois_quarts_dos')
        kit._coupe(D, 'deux', 'Ink regarde le portail se refermer', XP - 30.0, 30.0, 8.0, 26.0, N_E + FE + 30, True, 1.04)
        yield N_E
        D.fx_set(po, ferme_a=D.f - po['t0'])
        po['dur'] = D.f - po['t0'] + FE + 14
        kit.sfx(D, 'puissance/vent/aspiration_02', 0.40)
        plus_tard(FE - 4, lambda: kit.sfx(D, 'puissance/teleportation/disparition_pop_06', 0.45))
        yield FE + 24
        # Ink, seul face au vide
        kit._annule_triche(D)
        I.pose('neutre'); I.face = 1
        gros(I, taille=0.72, duree=80, pousse=1.03, label='Ink')
        yield 56
        I.pose('yeux_fermes')
        yield 26
        large(XI + 20.0, z=3.4, duree=190, pousse=0.92, label='fin, le toit', pieds=0.84, hc=40.0)
        I.pose('neutre')
        yield 150
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    # ---- musique : A sous les répliques (coupée net au gag #22), B pour le départ (fin naturelle du morceau sur la fin)
    mk = D.marks
    D.kit['s08'] = {k: mk.get(k) for k in ('mus', 'm8', 'g22', 'portail', 'fin')}
    if final and mk.get('fin') is not None:
        fin = mk['fin'] + 4
        a0 = mk['mus']; la = (mk['g22'] + 3 - a0) / 30.0
        lb = (fin - mk['portail']) / 30.0
        sb = max(20.0, 54.0 - lb)
        segs = morceaux_a(a0 / 30.0, la) + [((mk['portail'] + 6) / 30.0, sb, lb, 2.5, 0.0)]
        D.kit['s08']['segments'] = segs
        cles = [(0, -10.0), (mk['portail'], -10.0), (mk['portail'] + 50, -4.0), (D.N, -4.0)]
        kit.musique(D, musique_montee(segs, D.N), debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.0, cles=cles,
                    credit=CREDIT % (MP3, ', '.join('à %.1f s : %.1f–%.1f s' % (t0, s0, s0 + ln) for t0, s0, ln, _, _ in segs)))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée (musique calée)"""
    D = build(130.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s08 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 4) / 30.0, final=True)
    print('  [s08] repères (images) :', D.kit['s08'], '| durée', round(D.N / 30.0, 1), 's')
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(12, 40))
