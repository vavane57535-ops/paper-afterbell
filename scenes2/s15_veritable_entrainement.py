"""s15 « Le véritable entraînement » (film 2, acte III) — battements #0 à #31. Scène de MONTAGE (+ dialogue à la fin).

Le sommet de la montagne du Maître (décor `sommet`, état « dessin » hérité de s14), du JOUR au COUCHER (fondu de lumière
pendant les essais 4 et 5, lumière « crepuscule » pour le dernier entraînement). Evan et le Maître.
  #0–1   montage : Evan au centre des cercles d'entraînement, aura bleue énorme et instable (il dépense tout) ; le Maître lève
         la main ; l'aura se resserre, la lumière passe dans ses jambes puis dans son poing.
  #2–5   carton « Premier essai » : accélération, il TRAVERSE le rocher 1 (état « perce ») ; #3 « JE MAÎTRISE ! » ; #4 il
         repart et PERCUTE le rocher 2 (état « brise »), retombe assis ; #5 le Maître, blasé.
  #6     carton « Deuxième essai » : le parcours d'obstacles en sprint, sauts par-dessus les deux rochers, sans rien toucher.
  #7     carton « Troisième essai » : le Maître lance des projectiles d'énergie (or pâle) ; Evan saute, le projectile renverse
         le petit cairn qu'il devait protéger derrière lui ; il recommence : il dévie chaque projectile au contact du pixel
         (poing, crochet, pied) sans quitter sa place.
  #8     carton « Quatrième essai » : accélérations extrêmement courtes : il disparaît / réapparaît, images résiduelles.
  #9–13  la feuille : le Maître la lance ; #10 ; Evan disparaît, la feuille continue de tomber (c'est une image résiduelle
         qui s'efface), Evan est déjà derrière le Maître, la feuille dans la main ; #12 ; #13 le Maître sourit (yeux fermés).
  #14–29 carton « Dernier entraînement » (coucher) : le dispositif anti-cheat bleu flotte près de la main du Maître ;
         #19 rayon noir du Maître (comme celui de Chronox), Evan le bloque, #20 alerte RISQUE DE SUPPRESSION ; #22 le
         dispositif vole jusqu'à Evan et se fixe à son rôle (carte PROPRIÉTAIRE + bouclier bleu) ; dialogue en plans rapprochés.
  #30–31 Evan ferme les yeux, aura bleue STABLE ; la caméra s'éloigne du sommet.
Action légère avec engine/combat2.py (effets, sons, images résiduelles) ; Evan : vitesse, accélérations, déviation ; ni vol
ni rayon pour Evan. Musique : « Rise of Spirit » (#0–1) puis « Heroic Minority » (montage, basse sous le dialogue, remonte à la
fin) — une piste composée. Vent réel en ambiance.

  python3 -I scenes2/s15_veritable_entrainement.py build | png [images…] | (rien) -> out/film2/s15.mp4
"""
import os, sys, math, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, combat2, gfx, ui, paths, moves
from engine import decor2_lieu_sommet as SM
from engine.fx import fx
from engine.gfx import W, H, hexc

NOM = 's15'
MUS1 = 'assets/music/libres/08_espoir_remontee/rise_of_spirit.ogg'
MUS2 = 'assets/music/libres/08_espoir_remontee/heroic_minority.mp3'
CREDIT = ("« Rise of Spirit » et « Heroic Minority » par Alexandr Zhelanov (https://soundcloud.com/alexandr-zhelanov) — "
          "CC-BY 3.0, OpenGameArt")
XC = 260.0                         # centre des cercles d'entraînement
R1X, R2X = SM.ROCHERS[0]['x'], SM.ROCHERS[1]['x']
CAIRN_X = 292.0                    # le petit cairn à protéger (#7)
BLEU = '#4aa8ff'


def _o3(x):
    x = float(np.clip(x, 0.0, 1.0)); return 1 - (1 - x) ** 3


def _mel(c1, c2, u):
    a, b = hexc(c1), hexc(c2)
    return tuple(float(a[i] + (b[i] - a[i]) * u) for i in range(3))


def _ellipse(X, Y, rx, ry, n=22, rot=0.0):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = math.cos(rot), math.sin(rot)
    ex, ey = rx * np.cos(t), ry * np.sin(t)
    return np.stack([X + ex * c - ey * s, Y + ex * s + ey * c], 1).astype(np.float32)


# ================================================================================================ effets dessinés ici
@fx('s15_feuille')
def _feuille(dst, cam, age, dur, seed, p):
    """petite feuille verte (monde x, y ; ang en degrés ; alpha ; fantome 0..1 = image résiduelle pâle et bleutée)"""
    al = float(p.get('alpha', 1.0)) * min(1.0, (age + 1) / 3.0)
    if al <= 0.01: return
    X, Y = cam.w2s(float(p['x']), float(p['y']))
    z = cam.z
    L = float(p.get('taille', 4.6)) * z; w = L * 0.34
    if L < 2: return
    a = math.radians(float(p.get('ang', 0.0))); ca, sa = math.cos(a), math.sin(a)
    fa = float(p.get('fantome', 0.0))
    ts = np.linspace(0, 1, 15)
    prof = np.sin(np.pi * ts) ** 0.85
    up = [(L * (t - 0.5), w * q) for t, q in zip(ts, prof)]
    dn = [(L * (t - 0.5), -w * 0.8 * q) for t, q in zip(ts[::-1], prof[::-1])]
    tr = lambda u, v, s=1.0: (X + s * (u * ca - v * sa), Y - s * (u * sa + v * ca))
    pts = np.array([tr(u, v) for u, v in up + dn], np.float32)
    big = np.array([tr(u, v, 1.18) for u, v in up + dn], np.float32)
    if fa > 0.02:
        gfx.glow(dst, X, Y, L * 1.2, color=hexc('#9fd4ff'), gain=0.35 * al * fa)
    gfx.fill_poly(dst, big, _mel('#1c2a0c', '#3a5a80', fa), 0.85 * al * (1 - 0.5 * fa))
    gfx.fill_poly(dst, pts, _mel('#5d9630', '#cfeaff', fa), al * (1 - 0.45 * fa))
    hl = np.array([tr(u, v * 0.45) for u, v in up], np.float32)
    gfx.line_mask_draw(dst, [hl], _mel('#9ccf5a', '#ffffff', fa), width=max(1.0, 0.06 * L), alpha=0.6 * al, blur=0.5, additive=False)
    nerv = np.array([tr(-0.62 * L, 0.0), tr(0.5 * L, 0.0)], np.float32)
    gfx.line_mask_draw(dst, [nerv], _mel('#2f5016', '#6aa0d8', fa), width=max(1.0, 0.05 * L), alpha=0.8 * al, blur=0.4, additive=False)


@fx('s15_cairn')
def _cairn(dst, cam, age, dur, seed, p):
    """petit cairn de pierres plates (le « point » qu'Evan doit protéger) : x, d, n pierres empilées (0..3)"""
    al = min(1.0, (age + 1) / 3.0) * float(p.get('alpha', 1.0))
    if al <= 0.01: return
    pt = SM._proj(cam)
    x, d = float(p['x']), float(p.get('d', 0.0))
    X0, Y0, k0 = pt(x, 0.0, d); X0, Y0, k0 = float(X0), float(Y0), float(k0)
    sh, fl = p.get('ombre', (0.5, 0.25))
    gfx.fill_poly(dst, _ellipse(X0 - 4.0 * k0 * sh, Y0 + 0.4 * k0, 8.5 * k0, 1.9 * k0), (20, 26, 30), 0.38 * al, blur=1.5 * k0)
    pierres = [(0.0, 12.0, 3.6, '#7a7468'), (0.7, 9.2, 3.1, '#8d8678'), (-0.5, 6.4, 2.7, '#a19a8a')][:int(p.get('n', 3))]
    y = 0.0
    for i, (dx, w, h, c) in enumerate(pierres):
        Xc, Yc, k = pt(x + dx, y + h / 2.0, d); Xc, Yc, k = float(Xc), float(Yc), float(k)
        rot = (0.05 if i % 2 else -0.04)
        gfx.fill_poly(dst, _ellipse(Xc, Yc, w / 2.0 * k + 1.6, h / 2.0 * k + 1.6, rot=rot), hexc('#1d1914'), 0.92 * al)
        gfx.fill_poly(dst, _ellipse(Xc, Yc, w / 2.0 * k, h / 2.0 * k, rot=rot), hexc(c), al)
        gfx.fill_poly(dst, _ellipse(Xc + 0.12 * w * k, Yc - 0.22 * h * k, w * 0.32 * k, h * 0.18 * k, rot=rot), hexc('#d8cfbb'), 0.45 * al,
                      blur=0.4 * k)
        gfx.fill_poly(dst, _ellipse(Xc, Yc + 0.3 * h * k, w * 0.45 * k, h * 0.16 * k, rot=rot), hexc('#3d362c'), 0.35 * al, blur=0.4 * k)
        y += h * 0.86


@fx('s15_dispositif')
def _dispositif(dst, cam, age, dur, seed, p):
    """le DISPOSITIF ANTI-CHEAT : petit cristal hexagonal bleu lumineux qui tourne, anneau d'énergie ; x, y monde, r, alpha"""
    al = float(p.get('alpha', 1.0)) * min(1.0, (age + 1) / 8.0) * min(1.0, max(0.0, (dur - age) / 6.0))
    if al <= 0.01: return
    X, Y = cam.w2s(float(p['x']), float(p['y']))
    R = float(p.get('r', 3.4)) * cam.z
    if R < 1.5: return
    pul = 1.0 + 0.07 * math.sin(age * 0.35)
    gfx.glow(dst, X, Y, R * 4.2 * pul, color=hexc('#2a86ff'), gain=0.42 * al)
    gfx.glow(dst, X, Y, R * 1.8, color=hexc('#9fe0ff'), gain=0.5 * al)
    a0 = age * 0.05
    hexa = lambda r, sy=0.92: np.array([(X + r * math.cos(a0 + k * math.pi / 3), Y + r * sy * math.sin(a0 + k * math.pi / 3))
                                        for k in range(6)], np.float32)
    gfx.fill_poly(dst, hexa(R * 1.12), hexc('#0a1a44'), 0.9 * al)
    gfx.fill_poly(dst, hexa(R), hexc('#1d5fd8'), al)
    gfx.fill_poly(dst, hexa(R * 0.55), hexc('#bff0ff'), al)
    gfx.line_mask_draw(dst, [np.vstack([hexa(R), hexa(R)[:1]])], hexc('#8fd8ff'), width=max(1.2, 0.18 * R), alpha=0.8 * al,
                       blur=0.6, additive=True)
    rg = _ellipse(X, Y, R * 2.0, R * 0.55, n=40, rot=0.35 * math.sin(age * 0.04))
    gfx.line_mask_draw(dst, [np.vstack([rg, rg[:1]])], hexc('#59b8ff'), width=max(1.0, 0.12 * R), alpha=0.55 * al, blur=0.8,
                       additive=True)
    for i in range(4):                                         # paillettes qui tournent autour
        u = age * 0.09 + i * math.pi / 2
        gfx.glow(dst, X + 2.0 * R * math.cos(u), Y + 0.55 * R * math.sin(u), max(2.0, 0.35 * R), color=hexc('#dff6ff'),
                 gain=0.6 * al)


# ================================================================================================ interface
def ui_carton(dst, f, p):
    """carton de montage : l'intitulé du script seul (« Premier essai »…), bandeau sombre et filets or"""
    t = p['t']; dur = p.get('dur', 90)
    k = min(_o3((t + 1) / 8.0), _o3((dur - t) / 8.0))
    if k <= 0.01: return
    y0, y1 = H * 0.17, H * 0.35
    ui.fill_poly(dst, np.array([(0, y0), (W, y0 - 18), (W, y1 - 18), (0, y1)], np.float32), (12, 10, 14), 0.70 * k)
    ui.fill_poly(dst, np.array([(0, y0), (W, y0 - 18), (W, y0 - 11), (0, y0 + 7)], np.float32), hexc('#d8b050'), 0.95 * k)
    ui.fill_poly(dst, np.array([(0, y1 - 7), (W, y1 - 25), (W, y1 - 18), (0, y1)], np.float32), hexc('#d8b050'), 0.95 * k)
    wx = W * (1 - _o3((t + 1) / 12.0)) * 0.12
    s = ui.fit_size(p['l1'], 'anton', 132, W * 0.82, 0, 40)
    ui.put_text(dst, p['l1'], W / 2 - wx, H * 0.252, 'anton', s, '#ffffff', 6, '#000000', anchor='cm', alpha=k, spacing=1)


def ui_role(dst, f, p):
    """carte du rôle d'Evan (PROPRIÉTAIRE) : à tfix, le dispositif anti-cheat s'y fixe (bouclier bleu ; le filet passe au bleu)"""
    t = p['t']; dur = p.get('dur', 200); tf = p.get('tfix', 16)
    k_in = _o3((t + 1) / 7.0); k = min(k_in, _o3((dur - t) / 7.0))
    if k <= 0.01: return
    w, h = 560.0, 156.0
    x1 = W * 0.965; x0 = x1 - w; y0 = H * 0.07 - (1 - k_in) * 30
    u = float(np.clip((t - tf) / 8.0, 0.0, 1.0))
    col = _mel('#f0b232', BLEU, u)
    ui.fill_poly(dst, ui.rrect(x0 + 6, y0 + 9, x1 + 6, y0 + h + 9, 18), (0, 0, 0), 0.38 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y0 + h, 18), hexc(ui.KIT['card']), 0.95 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x0 + 10, y0 + h, 5), col, k)
    ui.put_text(dst, 'PROPRIÉTAIRE', x0 + 40, y0 + 26, 'montbold', 34, '#f0b232', alpha=k, spacing=2)
    ui.put_text(dst, 'Evan', x0 + 40, y0 + 74, 'monts', 56, ui.KIT['text'], alpha=k)
    if t >= tf - 10:                                           # le bouclier arrive et se fixe sur la carte
        v = float(np.clip((t - (tf - 10)) / 10.0, 0.0, 1.0)); v = 1 - (1 - v) ** 3
        cx, cy = x1 - 82.0, y0 + h / 2
        sx_, sy_ = cx - 420.0 * (1 - v), cy + 260.0 * (1 - v)
        sc = 46.0 * (1.9 - 0.9 * v) * (1.0 + 0.18 * max(0.0, 1.0 - abs(t - tf) / 5.0))
        pul = 0.75 + 0.25 * math.sin(t * 0.22)
        gfx.glow(dst, sx_, sy_, sc * 1.9, color=hexc('#2a86ff'), gain=(0.55 + 0.6 * max(0.0, 1 - abs(t - tf) / 8.0)) * k * pul)
        forme = [(0, -1.0), (0.82, -0.66), (0.74, 0.22), (0, 1.0), (-0.74, 0.22), (-0.82, -0.66)]
        sh1 = np.array([(sx_ + sc * a, sy_ + sc * b) for a, b in forme], np.float32)
        sh2 = np.array([(sx_ + sc * 0.66 * a, sy_ + sc * 0.66 * b) for a, b in forme], np.float32)
        ui.fill_poly(dst, sh1, hexc('#0b1c48'), 0.95 * k)
        ui.fill_poly(dst, np.array([(sx_ + sc * 0.9 * a, sy_ + sc * 0.9 * b) for a, b in forme], np.float32), hexc('#1d64e0'), k)
        ui.fill_poly(dst, sh2, hexc('#9fe2ff'), 0.9 * k)
        hx = np.array([(sx_ + sc * 0.32 * math.cos(q * math.pi / 3 + t * 0.04), sy_ + sc * 0.32 * math.sin(q * math.pi / 3 + t * 0.04))
                       for q in range(6)], np.float32)
        ui.fill_poly(dst, hx, hexc('#ffffff'), 0.85 * k)


ui.UI.update({'s15_carton': ui_carton, 's15_role': ui_role})


# ================================================================================================ musique (une piste composée)
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_s15(D, cles):
    """« Rise of Spirit » du début jusqu'au premier carton, puis « Heroic Minority » calée pour finir avec la scène"""
    m = D.marks; N = D.N
    f2 = m.get('essai1', 300)
    nom = 's15_musique_%d_%d.wav' % (f2, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's15_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's15_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        out = np.zeros((int((N + 90) / 30.0 * SR), 2), np.float32)

        def pose(src, s0, t0, dur, db, fi, fo):
            i0 = int(s0 * SR); n = int(dur * SR); j0 = int(t0 * SR)
            seg = src[i0:i0 + n].copy(); n = len(seg)
            if n <= 0 or j0 >= len(out): return
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi > 0:
                k = min(n, int(fi * SR)); g[:k] *= np.linspace(0, 1, k, dtype=np.float32)
            if fo > 0:
                k = min(n, int(fo * SR)); g[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
            n = min(n, len(out) - j0)
            out[j0:j0 + n] += seg[:n] * g[:n, None]
        R = _decode(MUS1)
        pose(R, 0.0, 0.0, min(len(R) / SR, f2 / 30.0 + 1.6), 0.0, 0.4, 2.2)
        Hm = _decode(MUS2)
        reste = (N - f2) / 30.0 + 0.6
        s0 = float(np.clip(127.0 - reste, 18.0, 60.0))
        pose(Hm, s0, max(0.0, f2 / 30.0 - 0.6), min(len(Hm) / SR - s0, reste + 1.0), -1.5, 1.2, 2.5)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.5, cles=sorted(cles), credit=CREDIT)


# ================================================================================================ la scène
def build(duree=150.0, final=False):
    D, S = kit.scene(duree, vue='r2:sommet:dessin', lumiere='jour')
    F = film2.Film(D, 15)
    M = F.acteur('Le Maître', x=140.0, face=1, d=18.0, pose='bras_croises')
    E = F.acteur('Evan', x=XC, face=-1, pose='charge_poings')
    GH = [kit.acteur(D, 'evan2', -2000.0, 1, 0.0, 'neutre_profil') for _ in range(3)]        # images résiduelles d'Evan
    for g in GH: g.visible = False; g.shadow = False
    TOUS = [M, E]
    C = combat2.Combat(D, S, E, M, bornes=(-700.0, 760.0))
    C.camera(False)
    C.poussiere = 'terre'; C.matiere = 'pierre'
    C.regle(E, scheme='blue'); C.regle(M, scheme='gold')
    st = dict(caches=[], dips=[], gi=0, disp=None, disp_suit=True)

    # ---------------------------------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    def garde(e):
        for q in (e if isinstance(e, list) else [e]):
            if q is not None: q['keep'] = True
        return e

    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*g):
        for a in TOUS:
            if a not in g and a.visible: a.visible = False; st['caches'].append(a)

    def gp(a, taille=0.82, tete=0.11, **kw):
        tous(); seul(a)
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def gpE(pose, taille=0.95, **kw):
        E.look(M); E.pose(pose)
        return gp(E, taille=taille, **kw)

    def champM(**kw):
        tous(); E.pose('neutre_profil')
        return kit.champ(D, M, E, **kw)

    def plan(cx, z, pieds=0.84, hc=26.0, duree=120, pousse=1.03, label=None, vers=None):
        tous()
        r = kit.plan_large(D, cx, z=z, pieds=pieds, hc=hc, duree=duree, pousse=pousse, label=label)
        if vers is not None: D.cam.to(duree, 'io', cx=vers)
        return r

    def suivre(a, n, avance=60.0, k=0.16):
        for _ in range(int(n)):
            D.cam.cx += (a.x + a.face * avance - D.cam.cx) * k
            yield 1

    def L(i, **kw):
        n = F.duree(i, kw.get('maxw'))
        st['dips'].append((D.f, D.f + n))
        yield from F.L(i, **kw)

    def carton(i, n=84):
        F.joue.append(i)                                       # intitulé du script (« Premier essai »…), seul à l'écran
        D.ui('s15_carton', n, l1=F.bat(i)['qui'])
        son('tech/notifications/cloche_bronze_02', 0.40)
        son('combat/whoosh/whoosh_moyen_03', 0.32)
        return n

    def main_de(a, nom, k=0):
        """point d'impact (bout de la main / du pied) de l'image k de `nom`, en monde"""
        an = a.sh.anim(nom)
        gk = an['frames'][min(k, len(an['frames']) - 1)]
        lr, lh = a.sh.lead_point(gk, an['faces'], False)
        return a.x + a.face * lr, a.y + lh

    def ambiance():
        while True:
            son('ambiance/vent/vent_parc_01', 0.30, dur=25.0, fi=2.0, fo=2.0)
            son('ambiance/vent/vent_fort_village_01', 0.08, dur=25.0, fi=3.0, fo=3.0)
            yield 22 * 30

    def fantome(a, alpha=0.6, n=14):
        """image résiduelle d'Evan à sa place actuelle : elle s'efface en n images"""
        g = GH[st['gi'] % len(GH)]; st['gi'] += 1
        g.warp(a.x, a.y); g.d = a.d; g.face = a.face; g.raw(a.gk, a.faces, a.air); g.visible = True

        def fond():
            for i in range(n):
                g.alpha = alpha * (1 - i / float(n)); yield 1
            g.visible = False; g.alpha = 1.0
        tache(fond())

    def eclair_bleu(x, y=0.0, f=0.5):
        C.effet('poussiere', x, 0.0, f, sens=0)
        decor2.choc(D, x, 0.0, 0.25 * f)

    def disp_bouge():
        """le dispositif flotte près de la main du Maître (psychokinésie) jusqu'à ce qu'il parte vers Evan"""
        k = 0
        while st['disp'] is not None:
            if st['disp_suit']:
                D.fx_set(st['disp'], x=M.x + M.face * 15.0, y=M.y + 27.0 + 1.6 * math.sin(k * 0.08))
            k += 1
            yield 1

    def lumiere_mix(u, dur):
        moves.mix_to(S, decor2.variante('sommet', 'crepuscule', 'brise'), u, dur)

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        tache(ambiance())
        # ======================================================== #0 : le sommet au matin ; Evan au centre des cercles
        au1 = garde(D.fx('r_aura', 100000, 'under', attach=E, h=62, l=26, couleur='bleu', eclairs=2, etincelles=12,
                         intensite=[(0, 0.0), (10, 1.25), (34, 0.85), (52, 1.35), (80, 0.95), (104, 1.4), (140, 1.0), (170, 1.35),
                                    (210, 1.0), (260, 1.3), (300, 1.1)]))
        au2 = garde(D.fx('r_aura', 100000, 'over', attach=E, h=62, l=26, couleur='bleu', devant=1.0, etincelles=0,
                         intensite=[(0, 0.0), (10, 0.7), (52, 0.8), (104, 0.75), (300, 0.7)]))
        E.play('charge_poings_serres', fps=7, loop='loop')
        kit._coupe(D, 'large', '#0 le sommet, le matin', 210.0, 150.0, 2.1, 46.0, 110, True, 1.05)
        D.cam.to(110, 'io', cx=235.0)
        C.son('aura', 0.5, at=E, dur=4.0, fo=1.0)
        D.mark('debut')
        yield 96
        # plan moyen : l'aura énorme, instable ; la terre tremble, des cailloux se soulèvent
        plan(XC, 7.2, pieds=0.88, hc=22.0, duree=90, pousse=1.05, label='#0 aura instable')
        C.son('grondement', 0.45, at=E, dur=3.0, fo=0.8)
        for i in range(84):
            if i % 14 == 0:
                C.effet('debris', XC + (12 if i % 28 else -12), 2.0, 0.25)
                C.effet('onde', XC, 0.0, 0.35, sol=True)
                decor2.choc(D, XC, 0.0, 0.25)
                decor2.lumiere(D, XC, 18, BLEU, 0.6, 110.0, 10)
            if i % 21 == 10: C.effet('eclair', XC + 6, 22.0, 0.5, 'blue', 0.0)
            yield 1
        # le Maître lève la main (sans un mot) : concentrer plutôt que dépenser
        M.play('parle_main_levee', fps=4, loop='once')
        gp(M, taille=0.78, duree=70, label='#1 le Maître')
        son('combat/whoosh/whoosh_tissu_01', 0.14)
        yield 62
        # ======================================================== #1 : l'aura se resserre ; l'énergie passe dans les jambes, puis le poing
        D.stop_fx(au1, 16); D.stop_fx(au2, 16)
        au1 = garde(D.fx('r_aura', 100000, 'under', attach=E, h=44, l=14, couleur='bleu', etincelles=4,
                         intensite=[(0, 0.0), (16, 0.55), (60, 0.42), (100, 0.5)], delay=6))
        plan(XC, 8.0, pieds=0.88, hc=20.0, duree=120, pousse=1.06, label='#1 concentration')
        E.pose('charge_poings')
        C.son('charge', 0.45, at=E, dur=2.0, fo=0.6)
        yield 34
        garde(D.fx('r_lueur', 34, 'over', x=XC, y=5.0, r=9.0, couleur='bleu', intensite=[(0, 0.0), (8, 0.9), (26, 0.9), (34, 0.0)]))
        son('puissance/teleportation/magie_resonance_01', 0.25)
        yield 30
        E.pose('pret_poings')
        hx, hy = main_de(E, 'pret_poings')
        garde(D.fx('r_lueur', 40, 'over', x=hx, y=hy, r=8.0, couleur='bleu', intensite=[(0, 0.0), (8, 1.0), (30, 1.0), (40, 0.0)]))
        son('puissance/teleportation/magie_resonance_02', 0.25)
        yield 46
        D.stop_fx(au1, 12)
        # ======================================================== #2 : « Premier essai » : il traverse le rocher 1
        D.mark('essai1')
        E.warp(300.0, 0.0); E.face = 1; E.pose('pret_poings')
        plan(420.0, 3.6, pieds=0.80, hc=26.0, duree=150, pousse=1.03, label='#2 premier essai')
        carton(2, 80)
        yield 40
        E.play('demarrage_super_vitesse', fps=20, loop='once')
        son('combat/whoosh/dash_rapide_01', 0.7)
        yield 13
        E.play('sprint_jambes_en_8', fps=26, loop='loop')
        E.trail_n = 5; E.trail_alpha = 0.45; E.trail_step = 1
        C._ruban(E, 16)
        C.son('dash', 0.8, at=E)
        C._sillage(E, 14, chaque=2, force=0.35)
        for i in range(12):
            E.x += 17.5
            if abs(E.x - R1X) < 9:
                SM.brise_rocher(D, 1, sens=1)
                C.son('debris', 0.9, at=R1X); C.son('mur', 0.7, at=R1X); D.cam.shake(9, 10)
            yield 1
        E.trail_n = 0
        E.play('derape', fps=14, loop='once')
        C.son('glisse', 0.6, at=E)
        C.effet('poussiere', E.x, 0.0, 0.8, sens=1)
        yield from D.move(E, x=524.0, dur=14, e='out')
        yield 16
        # ======================================================== #3 : « JE MAÎTRISE ! »
        E.face = -1
        gp(E, taille=0.62, tete=0.16, duree=90, label='#3 JE MAÎTRISE')
        yield 4
        yield from L(3, geste='poing_leve_victoire', fps=10, apres='poing_leve', pos='cri')
        # ======================================================== #4 : il percute le deuxième rocher
        plan(520.0, 5.4, pieds=0.84, hc=24.0, duree=90, pousse=1.03, label='#4 le deuxième rocher')
        yield 10
        E.face = 1; E.play('sprint', fps=24, loop='loop')
        C.son('whoosh2', 0.6, at=E)
        yield from D.move(E, x=541.0, dur=5, e='in')
        SM.brise_rocher(D, 2, sens=1)
        C.son('mur', 0.9, at=R2X); C.son('coup3', 0.6, at=R2X); C.son('debris', 0.8, at=R2X)
        D.cam.shake(12, 12)
        E.play('touche_lourd_assis', fps=10, loop='once')
        yield from D.move(E, x=508.0, dur=12, e='out', arc=7.0)
        C.son('chute', 0.6, at=E)
        C.effet('poussiere', E.x, 0.0, 0.5, sens=-1)
        yield 30
        # ======================================================== #5 : « Je vois cela. »
        M.pose('blase')
        gp(M, taille=0.8, duree=90, label='#5 le Maître')
        yield 10
        yield from L(5)
        yield 6
        # ======================================================== #6 : « Deuxième essai » : le parcours sans rien toucher
        E.warp(335.0, 0.0); E.face = 1; E.pose('pret_poings')
        plan(392.0, 4.4, pieds=0.82, hc=24.0, duree=150, pousse=1.02, label='#6 deuxième essai')
        carton(6, 80)
        E.play('trepigne_avant_depart', fps=16, loop='loop')
        son('combat/pas/pas_herbe_rapide_01', 0.3)
        yield 42
        tache(suivre(E, 120, avance=50.0, k=0.14))
        E.play('sprint', fps=24, loop='loop')
        E.trail_n = 4; E.trail_alpha = 0.4; E.trail_step = 1
        C.son('dash', 0.7, at=E)
        C._sillage(E, 90, chaque=3, force=0.3)
        yield from D.move(E, x=422.0, dur=8, e='lin')
        for xr, h, x1 in ((R1X, 52.0, 494.0), (R2X, 62.0, 616.0)):
            E.play('saute', fps=18, loop='once')
            C.son('whoosh1', 0.6, at=E)
            yield from D.move(E, x=x1, dur=13, e='lin', arc=h)
            C.effet('poussiere', E.x, 0.0, 0.45, sens=1); son('combat/pas/atterrissage_terre_01', 0.5)
            E.play('sprint', fps=24, loop='loop')
            yield from D.move(E, x=x1 + 34.0 if xr == R1X else 668.0, dur=4 if xr == R1X else 6, e='lin')
        E.trail_n = 0
        E.play('derape', fps=14, loop='once')
        C.son('glisse', 0.5, at=E)
        yield from D.move(E, x=700.0, dur=14, e='out')
        yield 8
        E.face = -1; E.pose('pouce_leve')
        yield 30
        # ======================================================== #7 : « Troisième essai » : protéger le cairn
        M.warp(95.0, 0.0); M.d = 0.0; M.face = 1; M.pose('neutre')
        E.warp(250.0, 0.0); E.face = -1; E.pose('garde')
        cairn = garde(D.fx('s15_cairn', 100000, 'under', x=CAIRN_X, d=0.0, n=3))
        plan(190.0, 4.6, pieds=0.82, hc=24.0, duree=200, pousse=1.03, label='#7 troisième essai')
        carton(7, 80)
        yield 52
        # 1re tentative : Evan esquive, le projectile renverse le cairn derrière lui
        M.play('tire_un_rayon', fps=10, loop='once')
        yield 4
        x0, y0 = main_de(M, 'tire_un_rayon', 1)
        b = D.fx('r_boule', 200, 'over', x=x0, y=y0, r=3.4, couleur='or', sol=0.0)
        C.son('whoosh1', 0.6, at=M); son('puissance/teleportation/magie_scintille_02', 0.3)
        x1, y1 = CAIRN_X - 2.0, 7.0
        n = int(math.hypot(x1 - x0, y1 - y0) / 7.0)
        saute_ = False
        for i in range(1, n + 1):
            u = i / float(n)
            bx, by = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            D.fx_set(b, x=bx, y=by)
            if not saute_ and bx > E.x - 62:
                saute_ = True
                E.play('saute', fps=16, loop='once'); C.son('whoosh1', 0.5, at=E)
                tache(D.move(E, x=E.x, dur=18, arc=40.0))
            yield 1
        D.stop_fx(b, 0)
        D.stop_fx(cairn, 0)
        cairn = garde(D.fx('s15_cairn', 100000, 'under', x=CAIRN_X, d=0.0, n=1))
        C.explosion(CAIRN_X, 8.0, 0.3, 'gold'); C.son('explosion1', 0.7, at=CAIRN_X)
        D.fx('r_debris', 50, 'over', x=CAIRN_X, y=6.0, n=10, force=4.0, dir=30.0, ouverture=90.0, matiere='pierre', taille=2.6)
        decor2.choc(D, CAIRN_X, 0.0, 0.4)
        yield 10
        E.pose('atterrit', 0)
        son('combat/pas/atterrissage_terre_02', 0.4)
        yield 6
        E.face = 1; E.pose('nerveux')
        son('combat/whoosh/whoosh_tissu_02', 0.2)
        yield 34
        # le Maître montre le cairn du doigt ; Evan comprend
        M.pose('pointe_du_doigt')
        gp(M, taille=0.78, duree=60, label='#7 il faut le protéger')
        yield 46
        E.face = -1; E.pose('reflexion')
        gp(E, taille=0.66, tete=0.15, duree=50, label='#7 Evan comprend')
        yield 40
        # il recommence : il dévie chaque projectile sans quitter sa place
        D.stop_fx(cairn, 0)
        cairn = garde(D.fx('s15_cairn', 100000, 'under', x=CAIRN_X, d=0.0, n=3))
        M.pose('neutre'); E.pose('garde')
        plan(185.0, 4.9, pieds=0.82, hc=24.0, duree=260, pousse=1.04, label='#7 il dévie tout')
        yield 18
        COUPS = [('coup_de_poing_2', 1, 150.0), ('crochet_trainee', 2, 120.0), ('coup_de_pied', 2, 205.0),
                 ('coup_de_poing_2', 1, 140.0), ('coup_de_pied_haut', 2, 110.0)]

        def projectile(coup, ki, ang, vit=7.5):
            M.play('tire_un_rayon', fps=12, loop='once')
            yield 3
            x0, y0 = main_de(M, 'tire_un_rayon', 1)
            hx, hy = main_de(E, coup, ki)
            e = garde(D.fx('r_boule', 300, 'over', x=x0, y=y0, r=3.2, couleur='or', sol=0.0))
            C.son('whoosh1', 0.5, at=M)
            n = max(6, int(math.hypot(hx - x0, hy - y0) / vit))
            lead = int(math.ceil(ki * 30.0 / 16.0)) + 1
            for i in range(1, n + 1):
                if i == n - lead: E.play(coup, fps=16, loop='once')
                u = i / float(n)
                D.fx_set(e, x=x0 + (hx - x0) * u, y=y0 + (hy - y0) * u)
                yield 1
            # contact : le projectile est dévié
            C.effet('etincelles', hx, hy, 0.7, 'gold', ang)
            C.effet('choc', hx, hy, 0.45, 'gold', ang)
            C.son('garde', 0.8, at=hx); D.cam.shake(5, 6)
            decor2.lumiere(D, hx, hy, '#ffc860', 0.8, 90.0, 8)
            kit.impact(D, E, 'projectile', 2, coup)
            a = math.radians(ang)
            vx, vy = math.cos(a) * vit * 1.5, math.sin(a) * vit * 1.5
            x, y = hx, hy
            for i in range(26):
                x += vx; y += vy; vy -= 0.05
                D.fx_set(e, x=x, y=y)
                yield 1
            D.stop_fx(e, 4)
            C.explosion(x, y, 0.22, 'gold')
            yield 8
            E.pose('garde')

        for j, (coup, ki, ang) in enumerate(COUPS):
            tache(projectile(coup, ki, ang))
            if j == 2:
                yield 12
                E.trail_n = 3; E.trail_alpha = 0.35; E.trail_step = 1
                plan(250.0, 8.0, pieds=0.86, hc=22.0, duree=120, pousse=1.04, label='#7 gros plan des déviations')
                E.trail_n = 3; E.trail_alpha = 0.35; E.trail_step = 1
                yield 14
            else:
                yield 26
        yield 34
        E.trail_n = 0
        E.pose('pret_poings')
        yield 16
        # ======================================================== #8 : « Quatrième essai » : accélérations extrêmement courtes
        D.stop_fx(cairn, 0)
        M.warp(95.0, 0.0); M.face = 1; M.pose('bras_croises')
        E.warp(300.0, 0.0); E.face = -1; E.pose('pret_poings')
        lumiere_mix(0.35, 240)
        plan(205.0, 3.9, pieds=0.80, hc=26.0, duree=240, pousse=1.04, label='#8 quatrième essai')
        carton(8, 80)
        yield 46
        for xn, pz in ((190.0, 'garde'), (330.0, 'pret_poings'), (232.0, 'garde'), (175.0, 'pret_poings'), (305.0, 'garde')):
            fantome(E, 0.55, 14)
            C.son('whoosh1', 0.55, at=E); son('combat/whoosh/dash_ultra_rapide_0%d' % (1 + int(xn) % 5), 0.35)
            eclair_bleu(E.x, 0.0, 0.5)
            E.warp(xn, 0.0); E.face = -1 if xn > M.x else 1; E.pose(pz)
            eclair_bleu(xn, 0.0, 0.45)
            M.face = 1 if xn > M.x else -1
            yield 15
        # la dernière : il apparaît juste devant le Maître, qui cligne des yeux
        fantome(E, 0.55, 14)
        C.son('whoosh1', 0.6, at=E)
        eclair_bleu(E.x, 0.0, 0.5)
        E.warp(M.x + 34.0, 0.0); E.face = -1; E.pose('pouce_leve')
        eclair_bleu(E.x, 0.0, 0.4)
        M.face = 1
        plan(M.x + 18.0, 8.2, pieds=0.86, hc=24.0, duree=70, pousse=1.03, label='#8 juste devant lui')
        M.play('cligne_des_yeux', fps=8, loop='once')
        yield 30
        M.pose('neutre')
        yield 24
        # ======================================================== #9 : la feuille
        M.warp(150.0, 0.0); M.face = 1; M.pose('neutre')
        E.warp(245.0, 0.0); E.face = -1; E.pose('neutre_profil')
        lumiere_mix(0.7, 230)
        plan(196.0, 6.2, pieds=0.86, hc=24.0, duree=110, pousse=1.04, label='#9 la feuille')
        yield 16
        M.play('lance_une_feuille', fps=8, loop='once')
        son('combat/whoosh/whoosh_tissu_03', 0.3)
        yield 4
        fx0, fy0 = main_de(M, 'lance_une_feuille', 1)
        lf = garde(D.fx('s15_feuille', 100000, 'over', x=fx0, y=fy0, ang=20.0, taille=4.6))
        fe = dict(x=fx0, y=fy0, ang=20.0, alpha=1.0, fantome=0.0, vy=0.0, t=0, actif=True)

        def feuille():
            """monte (lancée), puis tombe doucement en se balançant"""
            for i in range(1, 25):
                u = i / 24.0; s_ = 1 - (1 - u) ** 2
                fe['x'] = fx0 + (205.0 - fx0) * s_; fe['y'] = fy0 + (96.0 - fy0) * s_; fe['ang'] = 20.0 + 300.0 * u
                D.fx_set(lf, x=fe['x'], y=fe['y'], ang=fe['ang'])
                yield 1
            t = 0
            while fe['actif'] and fe['y'] > 1.5:
                t += 1
                fe['y'] -= 0.42 + 0.12 * math.sin(t * 0.14)
                fe['x'] = 205.0 + 13.0 * math.sin(t * 0.07)
                fe['ang'] = 8.0 + 34.0 * math.sin(t * 0.07 + 1.2)
                D.fx_set(lf, x=fe['x'], y=fe['y'], ang=fe['ang'], alpha=fe['alpha'], fantome=fe['fantome'])
                yield 1
        tache(feuille())
        yield 34
        # ======================================================== #10 : « Attrape-la avant qu'elle touche le sol. »
        M.pose('neutre')
        gp(M, taille=0.8, duree=100, label='#10 le Maître')
        yield 6
        yield from L(10)
        # ======================================================== #11 : Evan disparaît ; la feuille tombe… c'est une image résiduelle
        E.look(M)
        plan(220.0, 6.4, pieds=0.86, hc=24.0, duree=60, pousse=1.02, label='#11 Evan disparaît')
        yield 14
        fantome(E, 0.6, 12)
        son('combat/whoosh/dash_ultra_rapide_03', 0.5)
        eclair_bleu(E.x, 0.0, 0.45)
        E.visible = False
        yield 12
        # la feuille tombe « normalement » (plan serré qui la suit), puis s'efface
        z11 = 13.0
        kit._coupe(D, 'insert', '#11 la feuille tombe', fe['x'], fe['y'] + 2.0, z11, fe['y'], 70, True, 1.02)
        D.kit['cadre'] = None

        def cam_feuille(n):
            for _ in range(n):
                D.cam.cx += (fe['x'] - D.cam.cx) * 0.2; D.cam.cy += (fe['y'] + 2.0 - D.cam.cy) * 0.2
                yield 1
        tache(cam_feuille(44))
        yield 30
        for i in range(14):
            fe['fantome'] = min(1.0, fe['fantome'] + 0.07); yield 1
        # révélation : Evan est déjà derrière le Maître, la feuille dans la main ; l'image résiduelle s'efface
        # (r70_6 « tend_la_main » regarde à GAUCHE sur la planche, malgré le catalogue : face = -1 pour qu'il regarde à droite)
        E.warp(M.x - 40.0, 0.0); E.face = -1; E.pose('tend_la_main'); E.visible = True
        bx0, bx1, by0, by1 = kit.bbox(E)
        hxl, hyl = bx1 - 1.5, by0 + 0.60 * (by1 - by0)
        lf2 = garde(D.fx('s15_feuille', 100000, 'over', x=hxl + 1.0, y=hyl + 2.0, ang=-12.0, taille=4.6))
        plan(M.x - 14.0, 6.6, pieds=0.86, hc=24.0, duree=110, pousse=1.04, label='#11 déjà derrière lui')
        son('puissance/teleportation/magie_scintille_01', 0.25)
        for i in range(34):
            fe['alpha'] = max(0.0, 1.0 - i / 30.0); fe['fantome'] = 1.0
            yield 1
        fe['actif'] = False; D.stop_fx(lf, 0)
        yield 14
        # ======================================================== #12 : « Comme ça ? »
        gp(E, taille=0.66, tete=0.15, duree=80, cote=0.36, label='#12 Comme ça ?')
        yield 4
        yield from L(12, voile=0.85)                 # voile clair plus marqué : texte bleu lisible sur le sol brun
        # ======================================================== #13 : le Maître sourit légèrement
        M.pose('yeux_fermes_serein')
        gp(M, taille=0.86, duree=80, pousse=1.05, label='#13 le Maître sourit')
        son('ambiance/vent/vent_fort_arbres_01', 0.16, dur=4.0, fi=1.0, fo=1.5)
        yield 66
        D.stop_fx(lf2, 0)
        # ======================================================== #14 : « Dernier entraînement » : le coucher ; le dispositif bleu
        D.mark('dernier')
        decor2.pose(D, 'sommet', lumiere='crepuscule', etat='brise')
        M.warp(170.0, 0.0); M.face = 1; M.d = 0.0; M.pose('tend_la_main')
        E.warp(262.0, 0.0); E.face = -1; E.pose('neutre_profil')
        kit._coupe(D, 'large', '#14 le coucher', 225.0, 140.0, 2.3, 44.0, 150, True, 1.05)
        D.cam.to(150, 'io', cx=215.0)
        carton(14, 84)
        st['disp'] = garde(D.fx('s15_dispositif', 100000, 'over', x=M.x + 15.0, y=M.y + 27.0, r=3.4))
        tache(disp_bouge())
        son('puissance/teleportation/magie_scintille_04', 0.35)
        son('puissance/teleportation/magie_resonance_01', 0.25)
        yield 70
        tous()
        kit.plan_a_deux(D, M, E, duree=90, label='#14 le dispositif')
        decor2.lumiere(D, M.x + 15.0, 27.0, BLEU, 0.7, 90.0, 80)
        yield 56
        # ======================================================== #15–18
        gpE('portrait_serieux', duree=80, label='#15 Evan')
        yield 4
        yield from L(15)
        M.pose('tend_la_main')
        champM(duree=80, label='#16 le Maître')
        yield 6
        yield from L(16)
        gpE('portrait_neutre_sourire', duree=110, label='#17 Evan')
        yield 4
        yield from L(17)
        M.pose('blase')
        gp(M, taille=0.82, duree=80, label='#18 le Maître')
        yield 12
        yield from L(18, apres='neutre')
        # ======================================================== #19 : le rayon noir ; Evan le bloque
        tous()
        kit.plan_a_deux(D, M, E, duree=150, pousse=1.04, label='#19 le rayon noir')
        st['disp_suit'] = False
        D.fx_set(st['disp'], x=M.x - 12.0, y=M.y + 34.0)                # le dispositif s'écarte derrière lui
        yield 10
        M.play('tire_un_rayon', fps=8, loop='once')
        C.son('charge', 0.5, at=M, dur=1.0, fo=0.3)
        yield 5
        x0, y0 = main_de(M, 'tire_un_rayon', 1)
        E.pose('garde_bloque', 2)
        hx, hy = main_de(E, 'garde_bloque', 2)
        ray = garde(D.fx('r_faisceau', 100000, 'over', x0=x0, y0=y0, x1=hx, y1=hy, largeur=8.0, couleur='violet', sombre=True,
                         pousse=4))
        sph = garde(D.fx('r_boule', 100000, 'over', x=hx, y=hy, r=4.0, couleur='violet', sombre=True, eclairs=1))
        C.son('rayon_arc', 0.7, at=E, dur=3.2, fo=0.5); C.son('grondement', 0.5, at=E, dur=3.0, fo=0.6)
        D.cam.shake(6, 20)
        D.mark('rayon')

        def pousse_evan(n):
            for i in range(n):
                if i < 40: E.x += 0.4
                hx_, hy_ = main_de(E, 'garde_bloque', 2)
                D.fx_set(ray, x1=hx_, y1=hy_); D.fx_set(sph, x=hx_, y=hy_)
                if i % 8 == 0:
                    C.effet('poussiere', E.x + 6, 0.0, 0.35, sens=1)
                    C.effet('etincelles', hx_, hy_, 0.5, 'purple', 0.0)
                    decor2.lumiere(D, hx_, hy_, '#8a2be2', 0.8, 90.0, 9)
                if i % 13 == 6: D.glitch(3, 0.4)
                yield 1
        tache(pousse_evan(96))
        yield 26
        # ======================================================== #20 : RISQUE DE SUPPRESSION.
        gp(E, taille=0.64, tete=0.16, duree=70, pousse=1.05, label='#20 alerte')
        F.info('', F.texte(20), style='alerte', pos='haut', dur=96, scale=1.5)
        son('tech/bips/erreur_buzz_jeu_01', 0.7)
        D.glitch(10, 0.7); D.chroma(6, 12)
        yield 60
        tous()
        kit.plan_a_deux(D, M, E, duree=60, label='#20 le Maître arrête')
        yield 6
        D.stop_fx(ray, 6); D.stop_fx(sph, 6)
        M.pose('neutre')
        E.play('touche_bas_recule', fps=8, loop='once')
        C.son('onde', 0.5, at=E)
        yield 34
        E.pose('neutre_profil')
        st['disp_suit'] = True
        yield 10
        # ======================================================== #21 : « Les attaques de certains hackers… »
        n21 = F.duree(21, 1500)
        champM(duree=n21 // 2 + 30, label='#21 le Maître')
        yield 6
        tache(L(21, geste='parle_main_levee', fps=4, apres='neutre', maxw=1500))
        yield int(n21 * 0.55)
        gpE('portrait_serieux', duree=n21 // 2 + 20, label='#21 Evan écoute')
        yield n21 - int(n21 * 0.55) + 4
        # ======================================================== #22 : le dispositif se fixe au rôle d'Evan
        tous(); E.pose('neutre_profil')
        kit.plan_a_deux(D, M, E, duree=140, pousse=1.04, label='#22 le dispositif se fixe')
        yield 8
        M.play('psychokinese_tend_la_main', fps=6, loop='once')
        son('puissance/teleportation/magie_scintille_06', 0.4)
        st['disp_suit'] = False
        dx0, dy0 = M.x + 15.0, M.y + 27.0
        tx, ty = E.x + E.face * 2.0, E.y + 17.0
        for i in range(1, 29):
            u = i / 28.0; s_ = u * u * (3 - 2 * u)
            D.fx_set(st['disp'], x=dx0 + (tx - dx0) * s_, y=dy0 + (ty - dy0) * s_ + 14.0 * math.sin(math.pi * u))
            yield 1
        D.stop_fx(st['disp'], 0); st['disp'] = None
        D.ui('s15_role', 230, tfix=14)
        D.flash(4, alpha=0.35)
        D.fx('r_onde', 26, 'over', x=E.x, y=17.0, r=30.0, r0=4.0, plat=1.0, force=0.6, couleur='bleu')
        garde(D.fx('r_aura', 46, 'under', attach=E, h=48, l=16, couleur='bleu', intensite=[(0, 0.0), (6, 1.0), (30, 0.5), (46, 0.0)]))
        decor2.lumiere(D, E.x, 17.0, BLEU, 1.0, 120.0, 30)
        son('puissance/teleportation/magie_resonance_02', 0.5); son('tech/scan/scanner_rapide_01', 0.35)
        M.pose('neutre')
        E.pose('pret_poings')
        yield 14
        son('tech/bips/bip_appareil_02', 0.5)
        yield 36
        E.pose('neutre_profil')
        yield 30
        # ======================================================== #23 : « Cette protection empêchera… »
        n23 = F.duree(23)
        champM(duree=n23 // 2 + 40, label='#23 le Maître')
        yield 6
        tache(L(23, geste='parle_explique', fps=3, apres='neutre'))
        yield int(n23 * 0.5)
        gpE('portrait_main_poitrine', duree=n23 // 2 + 30, label='#23 Evan')
        yield n23 - int(n23 * 0.5) + 4
        # ======================================================== #24–29
        gpE('portrait_poing_determine', duree=120, label='#24 Evan')
        yield 4
        yield from L(24)
        M.pose('neutre')
        gp(M, taille=0.82, duree=100, label='#25 le Maître')
        yield 8
        yield from L(25)
        gpE('portrait_neutre_sourire', duree=90, label='#26 Evan')
        yield 4
        yield from L(26)
        M.pose('enseigne_main_levee')
        champM(duree=90, pousse=1.05, label='#27 le Maître')
        yield 10
        yield from L(27)
        # « Ah. » : un petit silence gêné
        E.look(M); E.pose('gene')
        gp(E, taille=0.66, tete=0.15, duree=80, label='#28 Ah.')
        yield 18
        yield from L(28)
        yield 10
        M.pose('neutre')
        z29 = 0.82 * H / kit.hauteur_debout(M)
        tous(); seul(M)
        kit._coupe(D, 'gros', '#29 le Maître', M.x + 0.14 * W / z29, M.y + 34.0 - 0.36 * H / z29, z29, M.y + 8.0, 200, True, 1.05)
        D.kit['cadre'] = M; D.kit['sx_parle'] = 0.36
        yield 8
        yield from L(29, geste='parle_main_levee', fps=4, apres='yeux_fermes_serein')
        yield 10
        # ======================================================== #30 : Evan ferme les yeux ; l'aura bleue devient stable
        D.mark('final')
        E.look(M); E.pose('portrait_yeux_fermes')
        gp(E, taille=0.95, duree=110, pousse=1.04, label='#30 il ferme les yeux')
        apo = garde(D.fx('r_aura', 110, 'under', attach=E, h=92, l=34, couleur='bleu', etincelles=8,
                         intensite=[(0, 0.0), (20, 0.7), (60, 0.85), (110, 0.85)]))
        apo2 = garde(D.fx('r_aura', 110, 'over', attach=E, h=92, l=34, couleur='bleu', devant=1.0, etincelles=0,
                          intensite=[(0, 0.0), (20, 0.4), (60, 0.5), (110, 0.5)]))
        decor2.lumiere(D, E.x, 30.0, BLEU, 0.8, 160.0, 110)
        C.son('aura', 0.45, at=E, dur=3.5, fi=0.6, fo=1.0)
        son('puissance/teleportation/magie_resonance_01', 0.3)
        yield 100
        D.stop_fx(apo, 0); D.stop_fx(apo2, 0)
        E.pose('neutre_profil')
        aS = garde(D.fx('r_aura', 100000, 'under', attach=E, h=46, l=15, couleur='bleu', etincelles=5, intensite=0.62))
        aS2 = garde(D.fx('r_aura', 100000, 'over', attach=E, h=46, l=15, couleur='bleu', devant=1.0, etincelles=0, intensite=0.35))
        plan(E.x - 10.0, 7.4, pieds=0.88, hc=22.0, duree=80, pousse=1.03, label='#30 aura stable')
        decor2.lumiere(D, E.x, 18.0, BLEU, 0.6, 110.0, 400)
        yield 72
        # ======================================================== #31 : la caméra s'éloigne du sommet
        tous()
        kit._coupe(D, 'large', '#31 la caméra s\'éloigne', 215.0, 60.0, 3.4, 28.0, 230, False, 1.0)
        D.cam.to(230, 'io', cx=150.0, cy=270.0, z=0.95, hc_base=190.0)
        yield 220
        D.mark('fin')
        D.stop_fx(aS, 0); D.stop_fx(aS2, 0)
        F.fin()
        yield D.N

    D.run(main())
    m = D.marks
    cles = [(0, 0.0)]
    if 'essai1' in m:
        cles += [(m['essai1'] - 20, 0.0), (m['essai1'] + 30, -3.0)]
    fd = m.get('dernier', D.N)
    for (a, b) in st['dips']:
        if a < fd:
            cles += [(a - 8, -3.0), (a, -10.0), (b, -10.0), (b + 10, -3.0)]
    if 'dernier' in m: cles += [(fd, -3.0), (fd + 80, -4.0), (fd + 140, -12.0)]
    if 'rayon' in m: cles += [(m['rayon'] - 10, -12.0), (m['rayon'] + 10, -8.0), (m['rayon'] + 90, -8.0), (m['rayon'] + 110, -12.0)]
    if 'final' in m: cles += [(m['final'] - 6, -12.0), (m['final'] + 60, -3.0)]
    # automatisation propre : tri, on garde la dernière valeur pour une même image
    dd = {}
    for f_, v in sorted(cles): dd[int(max(0, f_))] = v
    musique_s15(D, sorted(dd.items()))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0, final=True)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(18, 30))
