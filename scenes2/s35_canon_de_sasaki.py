"""s35 — « Le canon de Sasaki » (#0–33) : les cinq formes ultimes (Super Ashura, Hyper Erzo, Burning Luna, Super Ink, Super
Hanane) dans le ciel au-dessus du serveur, loin du clash Super Evan / Chronox cristal (espace profond, inserts).
Leurs attaques combinées se brisent sur l'aura de Chronox ; Sasaki arrive en volant avec son canon réparé ; le plan ; les cinq
transferts d'énergie (un par un, une couleur par perso, jauge du canon) ; ils perdent leurs formes, Erzo tombe, Ink le rattrape
et tient tout le monde en l'air ; Sasaki fonce vers l'espace dans une longue traînée multicolore.

  python3 -I scenes2/s35_canon_de_sasaki.py [build | png [images…]]   -> out/film2/s35.mp4

Raccords : s34 / s36 (duel de rayons tenu dans l'espace profond, XS = 8000, Y = 400 ; Super Evan à XS − 150, Chronox à XS + 90 ;
le point de choc assez près d'Evan, u ≈ 0,25–0,3) ; s36 #16–21 reprend les cinq EN FORME NORMALE tenus en l'air par Ink.
Musique (GUIDE_SCENES § 5) : « Boss Battle #2 [Symphonic Metal] » (nene, CC0) — ouverture puis la boucle fournie par l'auteur,
composées en un seul fichier (work/s35/), basse sous les répliques.
"""
import os, sys, math, glob
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
from engine import kit, film2, combat2, decor2, sprites, paths
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly, W, H
from engine.director import ease
import s33_s36_commun as K
import s28_fondateurs_unis  # noqa: F401  (enregistre la teinte « burning » de Burning Luna, comme s30)

FPS = 30
XS, Y = 8000.0, 400.0            # la bataille (espace profond), comme s34 / s36
CX, CY = 0.0, 300.0              # les cinq, dans le ciel au-dessus du serveur
MUS = 'assets/music/libres/05_bataille_epique/boss_battle_2_symphonic_metal.flac'
MUS_B = 'assets/music/libres/05_bataille_epique/boss_battle_2_symphonic_metal_boucle.flac'
CREDIT_MUS = "« Boss Battle #2 [Symphonic Metal] » par nene (OpenGameArt, CC0)"
SX = '#0c0018'                   # (non utilisé : Chronox ne parle pas ici)

# ------------------------------------------------------------------ le canon de Sasaki (réparé, cinq récepteurs)
L0, W0 = 34.0, 9.0               # longueur / épaisseur (unités monde ; Sasaki fait 31 de haut)
PORTS = (0.30, 0.44, 0.58, 0.72, 0.86)          # récepteurs sur le dessus (fraction de la longueur)
PCOUL = ('cyan', 'feu', 'rose', 'vert', 'or')   # Ink, Luna, Erzo, Hanane, Ashura


def _axes(ang, face):
    a = math.radians(ang if face > 0 else 180.0 - ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = (-uy, ux) if face > 0 else (uy, -ux)      # « dessus » du canon toujours vers le haut, même en miroir
    return ux, uy, nx, ny


@_fx.fx('s35_canon')
def _canon(dst, cam, age, dur, seed, p):
    """CANON DE SASAKI, réparé à la hâte (même acier et bague dorée que s16 / s27, en plus gros) : plaque rivetée, deux bandes
    de réparation, fils dénudés ; cinq RÉCEPTEURS sur le dessus (clapets qui s'escamotent : ouvert 0..1 ; r0..r4 = énergie
    reçue 0..1, une couleur par perso) ; veines d'énergie colorées dans le fût ; charge 0..1 (lueur multicolore à la bouche) ;
    surcharge 0..1 (l'acier rougit et vibre) ; jauge 0..2,2 (barre sur le flanc). p : x, y (poignée, monde), ang (°), face."""
    age = float(age)
    al = float(X2._kf(p, 'alpha', age, 1.0))
    if al <= 0.02: return
    z = cam.z
    face = p.get('face', 1) or 1
    x, y = float(p['x']), float(p['y'])
    ang = float(X2._kf(p, 'ang', age, 0.0))
    ux, uy, nx, ny = _axes(ang, face)
    sur = float(X2._kf(p, 'surcharge', age, 0.0))
    if sur > 0.01:
        rs = np.random.RandomState((int(seed) * 131 + int(age)) % (2 ** 31))
        x += (rs.rand() - 0.5) * 0.8 * sur; y += (rs.rand() - 0.5) * 0.8 * sur
    L, Wc = float(p.get('long', L0)), float(p.get('larg', W0))

    def P(u, v):
        return cam.w2s(x + ux * u + nx * v, y + uy * u + ny * v)

    def quad(u0, u1, v0, v1):
        return np.array([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], np.float32)

    def contour(poly, w=0.24, a=0.9):
        line_mask_draw(dst, [np.vstack([poly, poly[:1]])], (18, 18, 22), width=max(1.0, w * z), alpha=a * al, blur=0.0,
                       additive=False)

    def chaud(c):                                       # l'acier rougit avec la surcharge (couleurs BGR)
        return tuple(float(ci * (1 - 0.5 * sur) + h * 0.5 * sur) for ci, h in zip(c, (40, 70, 225)))

    crosse = quad(-5.0, 2.5, -Wc * 0.5, Wc * 0.38)
    poignee = quad(-2.6, 0.6, -Wc * 0.5 - 3.4, -Wc * 0.5 + 0.2)
    corps = quad(0.0, L * 0.8, -Wc / 2, Wc / 2)
    bout = quad(L * 0.8, L, -Wc * 0.36, Wc * 0.36)
    levre = quad(L * 0.95, L + 0.4, -Wc * 0.42, Wc * 0.42)
    bague = quad(L * 0.14, L * 0.22, -Wc / 2 - 0.35, Wc / 2 + 0.35)
    fill_poly(dst, poignee, chaud((40, 42, 48)), al)
    fill_poly(dst, crosse, chaud((52, 54, 62)), al)
    fill_poly(dst, corps, chaud((78, 84, 96)), al)
    fill_poly(dst, bout, chaud((56, 60, 68)), al)
    fill_poly(dst, levre, chaud((44, 46, 52)), al)
    fill_poly(dst, bague, tuple(float(v) for v in X2._c3('or')), al)
    line_mask_draw(dst, [np.array([P(0.6, Wc * 0.3), P(L * 0.78, Wc * 0.3)], np.float32)], (205, 214, 228),
                   width=max(1.0, 0.28 * z), alpha=0.55 * al, blur=0.0, additive=False)
    # réparations : plaque rivetée, deux bandes, fils dénudés sous le fût
    plaque = quad(L * 0.04, L * 0.12, -Wc * 0.42, Wc * 0.06)
    fill_poly(dst, plaque, chaud((112, 120, 132)), al); contour(plaque, 0.16, 0.7)
    for (uu, vv) in ((L * 0.055, -Wc * 0.33), (L * 0.105, -Wc * 0.33), (L * 0.055, -Wc * 0.03), (L * 0.105, -Wc * 0.03)):
        fill_poly(dst, quad(uu - 0.35, uu + 0.35, vv - 0.35, vv + 0.35), (190, 196, 206), al)
    for uc in (L * 0.5, L * 0.66):
        sk = 0.16 * Wc
        bd = np.array([P(uc - 1.1 - sk, -Wc / 2 - 0.3), P(uc + 1.1 - sk, -Wc / 2 - 0.3), P(uc + 1.1 + sk, Wc / 2 + 0.3),
                       P(uc - 1.1 + sk, Wc / 2 + 0.3)], np.float32)
        fill_poly(dst, bd, chaud((138, 178, 204)), al); contour(bd, 0.16, 0.8)
        line_mask_draw(dst, [np.array([P(uc - sk, -Wc / 2), P(uc + sk, Wc / 2)], np.float32)], (90, 120, 150),
                       width=max(1.0, 0.14 * z), alpha=0.7 * al, blur=0.0, additive=False)
    for k_, col in enumerate(((40, 40, 210), (40, 196, 236))):
        pts = [P(L * (0.30 + 0.16 * t), -Wc / 2 - 0.3 - (1.6 + 0.6 * k_) * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]
        line_mask_draw(dst, [np.array(pts, np.float32)], col, width=max(1.0, 0.3 * z), alpha=0.9 * al, blur=0.0, additive=False)
    for poly in (crosse, corps, bout):
        contour(poly)
    # veines d'énergie (une couleur par récepteur rempli), qui circulent vers la bouche
    for k, f in enumerate(PORTS):
        fil = float(X2._kf(p, 'r%d' % k, age, 0.0))
        if fil <= 0.02: continue
        col = tuple(float(v) for v in X2._c3(PCOUL[k]))
        vk = (-0.3 + 0.15 * k) * Wc
        pts = [P(u, vk + 0.35 * math.sin(u * 0.9 + age * 0.4 + k)) for u in np.linspace(1.0, L * 0.8, 18)]
        line_mask_draw(dst, [np.array(pts, np.float32)], col, width=max(1.0, 0.42 * z), alpha=0.85 * fil * al, blur=0.6)
        for j in range(3):
            uu = 1.0 + ((age * 1.4 + j * L * 0.27 + k * 4.0) % (L * 0.79))
            gx, gy = P(uu, vk)
            X2._sglow(dst, gx, gy, 1.1 * z, None, col, 0.7 * fil * al, p=1.5)
    # récepteurs : clapets qui s'escamotent, fenêtre qui s'allume à la couleur de celui qui donne son énergie
    ouv = float(X2._kf(p, 'ouvert', age, 0.0))
    for k, f in enumerate(PORTS):
        uc = L * f
        soc = quad(uc - 1.8, uc + 1.8, Wc / 2 - 0.3, Wc / 2 + 1.9)
        fill_poly(dst, soc, chaud((40, 42, 50)), al)
        fil = float(X2._kf(p, 'r%d' % k, age, 0.0))
        if ouv > 0.02:
            col = np.array(X2._c3(PCOUL[k]) if fil > 0.02 else (236, 236, 236), np.float32)
            it = min(1.0, (0.35 + 0.65 * fil) * ouv)
            c = tuple(float(v) for v in (np.array((30, 30, 34), np.float32) * (1 - it) + col * it))
            fill_poly(dst, quad(uc - 1.2, uc + 1.2, Wc / 2 + 0.2, Wc / 2 + 1.5), c, al)
            gx, gy = P(uc, Wc / 2 + 0.9)
            X2._sglow(dst, gx, gy, (1.2 + 2.2 * fil) * z, None, tuple(float(v) for v in col), (0.25 + 0.7 * fil) * ouv * al, p=1.5)
        lid = quad(uc - 1.8, uc - 1.8 + 3.6 * (1.0 - ouv), Wc / 2 + 0.2, Wc / 2 + 1.9)
        if ouv < 0.98: fill_poly(dst, lid, chaud((98, 104, 116)), al)
        contour(soc, 0.18, 0.85)
    # jauge sur le flanc
    jg = float(X2._kf(p, 'jauge', age, -1.0))
    if jg >= 0.0:
        u0, u1, v0, v1 = L * 0.14, L * 0.78, -Wc * 0.40, -Wc * 0.18
        fond = quad(u0, u1, v0, v1)
        fill_poly(dst, fond, (24, 24, 28), al)
        fr = min(1.0, jg / 2.2)
        if fr > 0.01:
            t = min(1.0, jg / 2.2)
            col = (60, 230, 90) if t < 0.45 else ((40, 210, 250) if t < 0.7 else (40, 60, 245))
            if jg >= 2.2 and int(age / 3) % 2: col = (230, 230, 255)
            fill_poly(dst, quad(u0 + 0.3, u0 + 0.3 + (u1 - u0 - 0.6) * fr, v0 + 0.3, v1 - 0.3), col, al)
        contour(fond, 0.14, 0.8)
    # charge : lueur multicolore à la bouche et le long du fût
    ch = float(X2._kf(p, 'charge', age, 0.0))
    if ch > 0.01:
        mx, my = P(L + 1.0, 0.0)
        for j in range(5):
            col = tuple(float(v) for v in X2._c3(PCOUL[(j + int(age / 4)) % 5]))
            a2 = math.radians(age * 9.0 + j * 72.0)
            X2._sglow(dst, mx + math.cos(a2) * 1.4 * z * ch, my + math.sin(a2) * 1.4 * z * ch, (2.5 + 4.5 * ch) * z, None, col,
                      0.55 * ch * al, p=1.4)
        X2._sglow(dst, mx, my, (1.2 + 2.2 * ch) * z, None, (255, 255, 255), 0.95 * ch * al, p=1.2)
        for j, uu in enumerate((L * 0.2, L * 0.45, L * 0.7)):
            gx, gy = P(uu, 0.0)
            col = tuple(float(v) for v in X2._c3(PCOUL[(j * 2 + int(age / 5)) % 5]))
            X2._sglow(dst, gx, gy, Wc * 0.9 * z * (0.6 + 0.4 * ch), None, col, 0.35 * ch * al, p=1.6)


def canon_point(gx, gy, ang, face, u, v):
    """point (u le long du fût, v vers le dessus) du canon posé en (gx, gy) -> monde"""
    ux, uy, nx, ny = _axes(ang, face)
    return gx + ux * u + nx * v, gy + uy * u + ny * v


# ------------------------------------------------------------------ musique composée : ouverture + la boucle de l'auteur
def musique_composee(N):
    import soundfile as sf
    a, sr = sf.read(kit._musique_48k(MUS), dtype='float32', always_2d=True)
    b, _ = sf.read(kit._musique_48k(MUS_B), dtype='float32', always_2d=True)
    need = int((N / float(FPS) + 3.0) * sr)
    x = a; n = 480                                                 # 10 ms de fondu enchaîné aux raccords (pas de clic)
    while len(x) < need:
        fd = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
        x = np.vstack([x[:-n], x[-n:] * (1 - fd) + b[:n] * fd, b[n:]])
    d = os.path.join(paths.ROOT, 'work', 's35'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 's35_boss_battle_n%d.wav' % N)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(d, 's35_boss_battle_n*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's35_boss_battle_n*_48k.wav')):
            os.remove(old)
        sf.write(p, x[:need], sr, subtype='FLOAT')
    return p


# ------------------------------------------------------------------ la scène
def build(duree=120.0):
    D, S = kit.scene(duree, vue='r2:ciel:trouee', lumiere='crepuscule')
    F = film2.Film(D, 35)
    # les cinq, formes ultimes, en ligne dans le ciel (ceux qui tirent à droite : leurs tirs ne traversent personne)
    IK = F.acteur('Ink', x=CX - 120, face=1, cle='superink')
    ER = F.acteur('Erzo', x=CX - 70, face=1, cle='hypererzo')
    LU = F.acteur('Luna', x=CX - 15, face=1); LU.skin = 'burning'
    AS = F.acteur('Ashura', x=CX + 40, face=1, cle='superashura')
    HN = F.acteur('Hanane', x=CX + 90, face=1, cle='superhanane')
    cinq = (IK, ER, LU, AS, HN)
    Y5 = {IK: CY + 8, ER: CY + 0, LU: CY + 10, AS: CY + 20, HN: CY + 6}
    OBS = {IK: ('levitation_calme', 0), ER: ('regarde_en_haut_fixe', 0), LU: ('regarde_en_haut_fixe', 0), AS: ('idle_vol', 0),
           HN: ('leve_la_tete', 0)}
    for a in cinq:
        a.y = Y5[a]; a.pose(K.nom(a, OBS[a][0]), OBS[a][1], air=True)
    SA = F.acteur('Sasaki', x=CX - 420, face=1)
    SA.y = CY + 8; SA.visible = False; SA.pose('vol_mains_vers_le_bas', 0, air=True)
    # la bataille, loin au-dessus (espace profond) : inserts
    E = F.acteur('Evan', x=XS - 150, face=1, cle='superevan')
    X = F.acteur('Chronox', x=XS + 90, face=-1, cle='chronox2')
    E.y = X.y = Y; E.visible = X.visible = False
    mk = getattr(build, 'marks', {})

    def main():
        C = combat2.Combat(D, S, E, X, bornes=(XS - 3000, XS + 3000), zmin=3.2)
        C.sol = -4000.0                                              # pas de sol (ni dans l'espace profond, ni dans le ciel)
        K.kit_evan(C, E); K.kit_chronox(C, X)
        C.camera(False)
        st = dict(du=None, ae=None, ax=None)
        auras = {}
        COUL_AURA = {IK: 'blanc', ER: 'rose', LU: 'feu', AS: 'or', HN: 'vert'}
        for a in cinq:
            auras[a] = K.aura(D, a, COUL_AURA[a], h=a.sh.stand_h * 1.55, intensite=0.6)
        bobs = {}

        def bob_on(*acts, amp=1.5):
            for k, a in enumerate(acts):
                if a in bobs: continue
                bobs[a] = K.flotte(D, a, amp=amp, per=62 + 7 * (k % 5))

        def bob_off(*acts):
            for a in acts:
                t = bobs.pop(a, None)
                if t is not None: t.alive = False

        # ---- vent : ambiance réelle sous le ciel (fichiers de 10 s enchaînés en fondu), coupée dans l'espace
        amb = dict(on=True, evs=[])

        def ambiance():
            k = 0
            while True:
                if amb['on']:
                    e = kit.sfx(D, 'puissance/vent/vent_continu_0%d' % (1, 2, 3, 5)[k % 4], 0.26, dur=9.6, fi=1.2, fo=1.4)
                    amb['evs'].append(e); k += 1
                    for _ in range(255):
                        if not amb['on']: break
                        yield 1
                else:
                    yield 1
        D.go(ambiance(), 'fx')

        def vent_coupe():
            amb['on'] = False
            for e in amb['evs']:
                if D.f < e['f'] + e.get('dur', 10.0) * FPS:
                    e['dur'] = max(0.12, (D.f - e['f']) / float(FPS) + 0.25); e['fo'] = min(0.25, e['dur'] / 2)
                    e['fi'] = min(e.get('fi', 0.0), e['dur'] / 2)
            amb['evs'] = []

        # ---- cadrages
        def cadre(cx, cy, z, pousse=1.02, label='large'):
            kit._annule_triche(D)
            return kit._coupe(D, label, None, cx, cy, z, cy, None, True, pousse)

        def plan_vol(*acts, marge=0.14, z=None, dy=0.0):
            bs = [kit.bbox(a) for a in acts]
            xl, xr = min(q[0] for q in bs), max(q[1] for q in bs)
            yb, yt = min(min(q[2], q[3]) for q in bs), max(max(q[2], q[3]) for q in bs)
            z = z or min((1 - 2 * marge) * W / max(1.0, xr - xl), 0.62 * H / max(1.0, yt - yb))
            return cadre((xl + xr) / 2, (yb + yt) / 2 + dy, z, label='groupe')

        def gros(a, **kw):
            kw.setdefault('taille', 0.95)
            kit.gros_plan(D, a, **kw)

        # ---- l'espace profond (inserts) : duel de rayons tenu, auras
        def espace(u=0.3):
            vent_coupe()
            K.coupe_fx(D)
            decor2.pose(D, 'espace', lumiere='espace', etat='profond')
            for a in cinq + (SA,): a.visible = False
            E.visible = X.visible = True
            st['ae'] = K.aura(D, E, 'or', intensite=0.75)
            st['ax'] = K.aura(D, X, 'violet', sombre=True, intensite=0.9)
            st['du'] = K.Duel(C, E, X, u=u, schemes=('blue', 'purple'), largeur=11.0, vol=0.45)
            C.sujets(E, X)

        def ciel(visibles):
            if st['du'] is not None: st['du'].stop(fondu=0); st['du'] = None
            K.lache_fx(D, st['ae'], st['ax'], fondu=0); st['ae'] = st['ax'] = None
            K.coupe_fx(D)
            E.visible = X.visible = False; E.jit = X.jit = 0.0
            decor2.pose(D, 'ciel', lumiere='crepuscule', etat='trouee')
            for a in visibles: a.visible = True
            amb['on'] = True

        # ---- tirs : lances du chaos, boules de feu, éclairs
        def tir(x0, y0, x1, y1, n, couleur, genre, fin=None, keep=False):
            def g():
                r = 2.0 if genre == 'lance' else 3.4
                b = D.fx('r_boule', n + 6, 'over', x=x0, y=y0, r=r, couleur=couleur, eclairs=1 if genre == 'lance' else 0,
                         sol=None)
                if keep: b['keep'] = True
                px, py = x0, y0
                for i in range(1, n + 1):
                    u = i / float(n)
                    x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
                    D.fx_set(b, x=x, y=y)
                    t = D.fx('r_trainee', 9 if genre == 'lance' else 8, 'under', x=px, y=py, x2=x, y2=y,
                             l=2.0 if genre == 'lance' else 4.2, couleur=couleur)
                    if keep: t['keep'] = True
                    px, py = x, y
                    yield 1
                D.stop_fx(b, 0)
                if fin: fin(x1, y1, couleur)
            return D.go(g(), 'fx')

        def eclair(x0, y0, x1, y1, n=8, fin=None):
            D.fx('r_eclair', n, 'over', x=x0, y=y0, x2=x1, y2=y1, couleur='vert', branches=2, epaisseur=0.5)
            if fin:
                def g():
                    yield max(1, n - 3)
                    fin(x1, y1, 'vert')
                D.go(g(), 'fx')

        def brise(x, y, couleur):
            """l'attaque se brise au contact de l'aura de Chronox : éclat, étincelles qui s'éteignent, l'aura frémit à peine"""
            D.fx('r_choc', 10, 'over', x=x, y=y, force=0.4, couleur='violet', sol=None)
            D.fx('r_etincelles', 18, 'over', x=x, y=y, n=10, vitesse=2.0, couleur=couleur, g=0.0, sol=None)
            D.fx('r_onde', 12, 'under', x=x, y=y, r=16, force=0.35, couleur='violet')
            C.son('puissance/electricite/decharge_tesla_0%d' % (1 + int(x) % 2), 0.35, at=X)

        # ---- le canon tenu par Sasaki (effet attaché : il suit Sasaki sans retard)
        GRIP = {'tenu': ((12.0, 5.0), 6.0), 'vol': ((14.0, 13.0), 0.0), 'haut': ((9.0, 25.0), 78.0)}
        CAN = D.fx('s35_canon', 10 ** 6, 'over', attach=SA, off=GRIP['vol'][0], face='auto', ang=GRIP['vol'][1], long=L0, larg=W0,
                   alpha=0.0, ouvert=0.0, charge=0.0, surcharge=0.0, jauge=-1.0)
        CAN['keep'] = True
        cst = dict(mode='vol')

        def can_age():
            return D.f - CAN['t0']

        def can_val(key, dflt=0.0):
            return float(X2._kf(CAN['p'], key, can_age(), dflt))

        def can_vers(key, v1, n):
            a0 = can_age()
            D.fx_set(CAN, **{key: [(a0, can_val(key)), (a0 + max(1, int(n)), float(v1))]})

        def can_mode(m):
            cst['mode'] = m
            CAN['off'] = GRIP[m][0]
            D.fx_set(CAN, ang=GRIP[m][1])

        def port(k, dv=1.5):
            (ox, oy), ang = GRIP[cst['mode']][0], GRIP[cst['mode']][1]
            return canon_point(SA.x + ox * SA.face, SA.y + oy, ang, SA.face, L0 * PORTS[k], W0 / 2 + dv)

        def bouche():
            (ox, oy), ang = GRIP[cst['mode']][0], GRIP[cst['mode']][1]
            return canon_point(SA.x + ox * SA.face, SA.y + oy, ang, SA.face, L0 + 1.0, 0.0)

        def main_de(a):
            lr, lh = a.sh.lead_point(a.gk, a.faces, a.air)
            return a.x + a.face * lr, a.y + lh

        # =============================== #0 : ils s'élèvent au-dessus du serveur, observent le clash au loin
        D.mark('debut')
        for a in cinq: a.y -= 110
        cadre(CX - 15, CY + 50, 4.0, pousse=1.03)
        # le clash, petit et lointain, en haut à droite (créé APRÈS la coupe, gardé jusqu'au départ vers l'espace)
        loin = D.fx('r_duel', 10 ** 6, 'under', xa=CX + 40, ya=CY + 150, xb=CX + 250, yb=CY + 160, u=0.35, couleur_a='or',
                    couleur_b='violet', sombre_b=True, largeur=2.4, pousse=1, sol=None)
        lc = D.fx('r_lueur', 10 ** 6, 'under', x=CX + 113, y=CY + 153, r=30, couleur='blanc', intensite=0.6, sol=False, pulsation=0.6)
        loin['keep'] = lc['keep'] = True
        kit.sfx(D, 'puissance/grondements/grondement_fond_01', 0.35, dur=7.0, fi=0.6, fo=2.0)
        for k, a in enumerate((ER, LU, IK, AS, HN)):
            def monte(a=a, k=k):
                yield 4 + 6 * k
                a.trail_n = 4; a.trail_alpha = 0.35; a.trail_step = 2
                C.son('whoosh2', 0.3, at=a)
                yield from D.move(a, y=Y5[a], dur=34, e='out')
                a.trail_n = 0
            kit.maintenant(D, monte())
        yield 72
        bob_on(*cinq)
        yield 34
        # =============================== #1 : attaques combinées (Ashura, Luna, Hanane), vers le clash
        D.mark('tirs')
        plan_vol(LU, AS, HN, marge=0.2, dy=14)
        # tirs vers le haut à droite (≈ 32°) : vers le clash, au-dessus des têtes des autres
        dx, dy = math.cos(math.radians(32)), math.sin(math.radians(32))
        AS.play('lance_du_chaos', fps=12, loop='once')
        yield 3
        for j in range(3):
            hx, hy = main_de(AS)
            tir(hx, hy, hx + 420 * dx, hy + 420 * dy + 8 * j, 22, 'or', 'lance')
            C.son('puissance/teleportation/magie_scintille_0%d' % (3 + j), 0.5, at=AS); C.son('whoosh1', 0.4, at=AS)
            yield 4
        LU.play('lance_boule_de_feu', fps=16, loop='once')
        yield 7
        for j in range(2):
            hx, hy = main_de(LU)
            tir(hx, hy, hx + 420 * dx, hy + 420 * dy - 10 * j, 26, 'feu', 'boule')
            C.son('puissance/feu/boule_de_feu_0%d' % (2 + j), 0.55, at=LU)
            yield 6
        HN.play('eclair_du_doigt', fps=10, loop='once')
        yield 3
        for j in range(2):
            hx, hy = main_de(HN)
            eclair(hx, hy, hx + 300 * dx, hy + 300 * dy + 20 * j, n=9)
            C.son('puissance/electricite/decharge_tesla_0%d' % (1 + j), 0.6, at=HN); C.son('eclair', 0.4, at=HN)
            yield 6
        yield 14
        AS.pose('idle_vol', 0, air=True); LU.pose('regarde_en_haut_fixe', air=True); HN.pose('leve_la_tete', air=True)
        D.stop_fx(loin, 0); D.stop_fx(lc, 0)
        # =============================== #2 : dans l'espace, leurs attaques se brisent sur l'aura de Chronox
        espace(u=0.3)
        cadre((E.x + X.x) / 2 + 30, Y + 2, 3.9, pousse=1.03)
        D.cam.shake(1.5, 40)
        R = X.sh.stand_h * 0.78
        cxh, cyh = X.x, X.y + X.sh.stand_h * 0.5
        yield 16
        salve = [(-250, -190, 'or', 'lance', 0), (-215, -205, 'or', 'lance', 4), (-180, -215, 'or', 'lance', 8),
                 (-300, -150, 'feu', 'boule', 12), (-270, -175, 'feu', 'boule', 18)]
        for (ox, oy, c, g_, t0) in salve:
            def lance(ox=ox, oy=oy, c=c, g_=g_, t0=t0):
                yield t0
                x0, y0 = cxh + ox, cyh + oy
                dd = math.hypot(cxh - x0, cyh - y0)
                x1, y1 = cxh - (cxh - x0) / dd * R, cyh - (cyh - y0) / dd * R
                tir(x0, y0, x1, y1, 20, c, g_, fin=brise)
            kit.maintenant(D, lance())
        for (ox, oy, t0) in ((-230, -230, 24), (-160, -240, 29)):
            def foudre(ox=ox, oy=oy, t0=t0):
                yield t0
                x0, y0 = cxh + ox, cyh + oy
                dd = math.hypot(cxh - x0, cyh - y0)
                eclair(x0, y0, cxh - (cxh - x0) / dd * R, cyh - (cyh - y0) / dd * R, n=8, fin=brise)
                C.son('puissance/electricite/decharge_tesla_01', 0.5, at=X)
            kit.maintenant(D, foudre())
        yield 40
        gros(X, taille=0.62, cote=0.62)                             # il ne détourne même pas les yeux
        st['du'].jb = 0.6
        for k_ in range(3):
            x0, y0 = cxh - 160 + 30 * k_, cyh - 180
            dd = math.hypot(cxh - x0, cyh - y0)
            def tard(k_=k_, x0=x0, y0=y0, dd=dd):
                yield 3 + 7 * k_
                tir(x0, y0, cxh - (cxh - x0) / dd * R, cyh - (cyh - y0) / dd * R, 12, ('or', 'feu', 'or')[k_],
                    ('lance', 'boule', 'lance')[k_], fin=brise)
            kit.maintenant(D, tard())
        yield 52
        # =============================== #3–5 : réactions, dans le ciel
        D.mark('dial1')
        ciel(cinq)
        gros(ER, cote=0.3)
        yield from F.L(3, cadre=None, pose=K.nom(ER, 'colere_garde_face', 'poings_entrechoques_fixe'))
        gros(IK, cote=0.32)
        yield from F.L(4, cadre=None, pose=K.nom(IK, 'poing_serre', 'neutre'))
        gros(LU, cote=0.32)
        yield from F.L(5, cadre=None, pose=K.nom(LU, 'surprise_de_face', 'main_a_la_bouche'))
        # insert : Evan tient à peine, le point de choc se rapproche de lui
        espace(u=0.3)
        gros(E, taille=0.85)
        st['du'].vers(0.2, 50); st['du'].ja = 2.5
        C.son('ambiance/coeur/battement_coeur_lent_01', 0.45, dur=1.8, fo=0.4)
        yield 50
        # =============================== #6 : Sasaki arrive en volant, canon réparé
        D.mark('arrivee')
        ciel(cinq)
        for a in cinq: a.pose(K.nom(a, OBS[a][0]), OBS[a][1], air=True)
        plan_vol(*cinq, marge=0.16, dy=8)
        D.cam.to(46, 'io', cx=D.cam.cx - 70, z=D.cam.z * 0.92)
        yield 10
        SA.warp(CX - 430, CY - 30); SA.visible = True; SA.face = 1
        SA.play('vol_en_avant', fps=14, loop='loop', air=True); can_mode('vol'); D.fx_set(CAN, alpha=1.0)
        SA.trail_n = 5; SA.trail_alpha = 0.4; SA.trail_step = 2
        C.son('dash', 0.6, at=SA); C.son('whoosh3', 0.45, at=SA)
        yield from D.move(SA, x=CX - 205, y=CY + 8, dur=30, e='out')
        SA.trail_n = 0
        SA.play('vol_mains_vers_le_bas', fps=9, loop='loop', air=True); can_mode('tenu')
        bob_on(SA, amp=1.2)
        yield 10
        # =============================== #7–8 : « LES GARS ! » ; tout le monde se tourne vers lui
        D.mark('dial2')
        gros(SA, taille=0.8, cote=0.34)
        yield from F.L(7, cadre=None, pose='vol_crie', pos='cri')
        SA.play('vol_mains_vers_le_bas', fps=9, loop='loop', air=True)
        plan_vol(SA, *cinq, marge=0.1, dy=6)
        TOURNE = {IK: 'neutre', ER: 'neutre_garde_profil', LU: 'en_garde', AS: 'garde_prete', HN: 'neutre_poings_sur_hanches'}
        for k, a in enumerate(cinq):
            yield 3
            a.face = -1; a.pose(K.nom(a, TOURNE[a], OBS[a][0]), air=True)
        yield 26
        # =============================== #9–16 : le plan
        gros(SA, taille=0.8, cote=0.34)
        yield from F.L(9, cadre=None)
        gros(ER, cote=0.66)
        yield from F.L(10, cadre=None, pose=K.nom(ER, 'parle_bouche_ouverte'), pos='cri')
        gros(SA, taille=0.8, cote=0.34)
        yield from F.L(11, cadre=None)
        gros(IK, cote=0.66)
        yield from F.L(12, cadre=None, pose=K.nom(IK, 'hesite_main_levee', 'neutre'))
        gros(SA, taille=0.8, cote=0.34)
        yield from F.L(13, cadre=None)
        gros(AS, cote=0.66)
        yield from F.L(14, cadre=None, pose=K.nom(AS, 'bras_croises', 'garde_prete'))
        gros(SA, taille=0.8, cote=0.34)
        yield 22                                                     # il hésite…
        yield from F.L(15, cadre=None, pause=8)
        plan_vol(SA, *cinq, marge=0.1, dy=6)                         # silence gêné : tout le monde le regarde
        yield 34
        gros(ER, cote=0.66)
        yield from F.L(16, cadre=None, pose=K.nom(ER, 'facepalm'))
        # =============================== #17–18 : il ouvre les récepteurs
        bob_off(SA)
        gros(SA, taille=0.8, cote=0.3)
        yield 8
        can_vers('ouvert', 1.0, 22)
        C.son('tech/servos/servo_moyen_45deg', 0.6, at=SA); C.son('tech/servos/verin_pneumatique_01', 0.45, at=SA)
        yield 12
        kit.sfx(D, 'tech/bips/bip_appareil_01', 0.45)
        yield 18
        yield from F.L(18, cadre=None)
        # =============================== #19–22 : les transferts, un par un
        D.mark('transfert')
        for a in cinq: bob_off(a)
        SA.pose('vol_mains_vers_le_bas', 0, air=True)                  # immobile : il tient le canon à deux mains
        # places autour du canon (récepteurs : 0 Ink, 1 Luna, 2 Erzo, 3 Hanane, 4 Ashura)
        P = [port(k) for k in range(5)]
        AS.face = -1; AS.pose('tir_une_main', 3, air=True)
        lr, lh = AS.sh.lead_point(AS.gk, AS.faces, AS.air)
        PL = {AS: (P[4][0] + lr - 1.0, P[4][1] - lh + 0.5),
              HN: (P[3][0] + 22.0, P[3][1] + 24.0),
              LU: (P[1][0] - 14.0, P[1][1] + 20.0),
              ER: (P[2][0] + 10.0, P[2][1] - 62.0),
              IK: (P[0][0] - 20.0, P[0][1] - 64.0)}
        FACE = {AS: -1, HN: -1, LU: 1, ER: -1, IK: 1}
        DON = {AS: ('tir_une_main', 3), HN: ('eclair_du_doigt', 1), LU: ('paume_ouverte', 0), ER: ('bras_tendus_devant', 0),
               IK: ('main_tendue_psychokinese', 0)}
        PK = {IK: 0, LU: 1, ER: 2, HN: 3, AS: 4}
        flux = {}
        xs_ = [PL[a][0] for a in cinq] + [SA.x - 20]; ys_ = [PL[a][1] for a in cinq] + [P[3][1] + 58]
        cxT, cyT = (min(xs_) + max(xs_)) / 2 + 6, (min(ys_) + max(ys_)) / 2 + 8
        zT = min(0.8 * W / (max(xs_) - min(xs_) + 40), 0.8 * H / (max(ys_) - min(ys_) + 20))
        AS.pose('idle_vol', 0, air=True); AS.face = -1

        def rejoint(a, dur=16):
            a.face = -1 if PL[a][0] < a.x else 1
            a.trail_n = 4; a.trail_alpha = 0.4; a.trail_step = 2
            C.son('whoosh2', 0.4, at=a)
            yield from D.move(a, x=PL[a][0], y=PL[a][1], dur=dur, e='io')
            a.trail_n = 0
            a.face = FACE[a]; a.pose(K.nom(a, DON[a][0]), DON[a][1], air=True)

        def donne(a, n=24):
            k = PK[a]
            if a is HN:
                hx, hy = main_de(a)
                e = D.fx('r_eclair', 10 ** 6, 'over', x=hx, y=hy, x2=P[k][0], y2=P[k][1], couleur='vert', branches=1,
                         epaisseur=0.35, rythme=2)
            elif a is AS:
                e = D.fx('r_eclair', 10 ** 6, 'over', x=P[k][0], y=P[k][1], r=4.0, n=3, couleur='or', epaisseur=0.3, rythme=3)
            else:
                hx, hy = main_de(a)
                e = D.fx('r_faisceau', 10 ** 6, 'under', x0=hx, y0=hy, x1=P[k][0], y1=P[k][1], largeur=1.5, couleur=PCOUL[k],
                         pousse=8, impact=False, eclairs=1, chaleur=0, bulbe=0, sol=None)
            e['keep'] = True; flux[a] = e
            D.fx('r_lueur', 30, 'over', x=P[k][0], y=P[k][1], r=[(0, 3), (12, 12), (30, 6)], couleur=PCOUL[k], intensite=0.9, sol=False)
            C.son('charge', 0.45, at=a); C.son('puissance/teleportation/magie_scintille_0%d' % (4 + k % 4), 0.5, at=a)
            can_vers('r%d' % k, 1.0, n)

        # #19 : Ashura s'avance le premier, pose la main sur le canon
        cadre(cxT, cyT, zT * 0.92)
        yield 6
        yield from rejoint(AS, 18)
        yield 4
        donne(AS)
        decor2.lumiere(D, P[4][0], P[4][1], '#ffc040', 0.8, 60, 30)
        yield 30
        gros(AS, taille=0.8, cote=0.7)                               # #20 : la main sur le canon, dans le cadre
        yield from F.L(20, cadre=None)
        # #21 : Luna le rejoint, puis Erzo ; Hanane et Ink transmettent aussi leur énergie
        cadre(cxT, cyT, zT, pousse=1.04)
        for a in (LU, ER, HN, IK):
            yield from rejoint(a, 15)
            yield 3
            donne(a)
            yield 22
        # #22 : le canon brille de toutes les couleurs, des éclairs parcourent sa structure
        gros(SA, taille=0.62, cote=0.36)
        can_vers('charge', 1.0, 40)
        gx, gy = port(2, dv=-W0 / 2)
        arcs = D.fx('r_eclair', 10 ** 6, 'over', x=gx, y=gy, r=L0 * 0.62, n=4, couleur='blanc', epaisseur=0.3, rythme=3)
        arcs['keep'] = True
        C.son('puissance/electricite/decharge_tesla_02', 0.6, at=SA); C.son('puissance/charge/charge_longue_01', 0.55, at=SA)
        D.cam.shake(1.2, 60)
        yield 50
        # =============================== #23–26 : capacité énergétique
        cadre(cxT, cyT, zT * 1.02, pousse=1.05)
        D.fx_set(CAN, jauge=[(can_age(), 0.0), (can_age() + 30, 1.0), (can_age() + 75, 1.5), (can_age() + 118, 2.2),
                             (can_age() + 10 ** 6, 2.2)])
        n23 = 44
        F.carte(23, style='info', pos='hd', dur=n23, son='tech/bips/bip_appareil_01')
        yield n23
        F.info('Capacité énergétique', F.texte(24), style='role', pos='hd', dur=42); kit.sfx(D, 'tech/bips/bip_appareil_02', 0.6)
        can_vers('surcharge', 0.4, 40)
        yield 42
        F.info('Capacité énergétique', F.texte(25), style='alerte', pos='hd', dur=42); kit.sfx(D, 'tech/bips/bip_appareil_03', 0.7)
        can_vers('surcharge', 0.8, 40); D.fx_set(arcs, couleur='rouge')
        D.cam.shake(1.8, 42)
        yield 42
        D.mark('limite')
        F.info('Capacité énergétique', F.texte(26), style='alerte', pos='hd', dur=78)
        kit.sfx(D, 'tech/bips/acces_refuse_buzzer_01', 0.6)
        can_vers('surcharge', 1.0, 20)
        bx_, by_ = bouche()
        D.fx('r_etincelles', 30, 'over', x=bx_, y=by_, n=18, vitesse=2.6, couleur='blanc', g=0.0, sol=None)
        D.cam.shake(2.6, 50)
        yield 30
        # =============================== #27 : les cinq perdent leurs transformations, l'un après l'autre
        NORMAL = {AS: ('ashura', 'regarde_en_haut'), LU: (None, 'regarde_en_haut_fixe'), HN: ('hanane', 'leve_la_tete'),
                  IK: ('ink', 'levitation_aura'), ER: ('erzo', 'chute_bras_ecartes')}
        fils = {}

        def perd(a):
            a.flash(6, 1.0)
            D.fx('r_lueur', 22, 'over', x=a.x, y=a.y + a.sh.stand_h * 0.5, r=[(0, 6), (6, 26), (22, 10)], couleur=COUL_AURA[a],
                 intensite=0.9, sol=False)
            D.fx('r_etincelles', 26, 'over', x=a.x, y=a.y + a.sh.stand_h * 0.5, n=14, vitesse=1.6, couleur=COUL_AURA[a], g=0.12,
                 sol=None)
            C.son('puissance/charge/descente_puissance_0%d' % (1 + len(fils) % 5), 0.5, at=a)
            K.lache_fx(D, auras.pop(a, None) or [], fondu=10)
            K.lache_fx(D, flux.pop(a, None), fondu=6)
            cle, pz = NORMAL[a]
            if a is LU:
                a.skin = None
            else:
                a.char = cle; a.sh = sprites.sheet(cle); a.mid = a.sh.stand_h * 0.48
            a.pose(K.nom(a, pz), 0, air=True)

        def tient(a):
            """Ink le tient en l'air : fil de télékinésie cyan + liseré cyan"""
            S.rim(a, '#5ff4ff', amt=1.0, light=None, halo=0.8)
            hx, hy = main_de(IK)
            e = D.fx('r_faisceau', 10 ** 6, 'under', x0=hx, y0=hy, x1=a.x, y1=a.y + a.sh.stand_h * 0.45, largeur=1.2, couleur='cyan',
                     pousse=8, impact=False, eclairs=0, chaleur=0, bulbe=0, sol=None)
            e['keep'] = True; fils[a] = e
            C.son('puissance/teleportation/magie_resonance_01', 0.35, at=a, dur=1.6, fo=0.5)

        D.mark('perte')
        plan_vol(SA, *cinq, marge=0.12)
        for a in (AS, LU, HN):
            perd(a)
            yield 6
            yield from D.move(a, y=a.y - 5, dur=6, e='in')
            tient(a)
            yield 8
        perd(IK)
        auras[IK] = K.aura(D, IK, 'cyan', h=IK.sh.stand_h * 1.4, intensite=0.55)     # sa propre lévitation (télékinésie)
        IK.pose(K.nom(IK, 'main_tendue_psychokinese', 'levitation_aura'), 0, air=True)
        for a, e in fils.items():
            hx, hy = main_de(IK); D.fx_set(e, x0=hx, y0=hy)
        yield 16
        # #28 : Erzo, redevenu normal, tombe aussitôt
        D.mark('chute')
        perd(ER)
        ER.pose('chute_bras_ecartes', 0, air=True)
        y0 = ER.y; vy = 0.0
        C.son('whoosh3', 0.5, at=ER)
        for i in range(16):
            vy += 0.9; ER.y -= vy
            yield 1
        # #29 : « AH, MERDE ! » (il tombe, la caméra descend avec lui)
        gros(ER, taille=0.9, cote=0.4, douce=False)
        D.fx('r_vent', 66, 'over', dir=90, n=22, vitesse=60, alpha=0.4, couleur='blanc')
        D.cam.to(66, 'lin', cy=D.cam.cy - 66 * 2.2)

        def tombe():
            for _ in range(66):
                ER.y -= 2.2
                yield 1
        kit.maintenant(D, tombe())
        yield from F.L(29, cadre=None, pose=K.nom(ER, 'peur_tombe_a_la_renverse', 'tombe_a_la_renverse_cri'), pos='cri', pause=0)
        # #30 : Ink le rattrape par télékinésie ; il tient aussi Luna, Ashura et Hanane
        ER.pose('chute_bras_ecartes', 0, air=True)
        cadre((IK.x + ER.x) / 2 + 20, (IK.y + ER.y) / 2 + 16, min(4.2, 0.78 * H / (IK.y - ER.y + 70)), pousse=1.02)
        D.cam.to(60, 'io', cy=IK.y - 20, z=min(5.6, D.cam.z * 1.35))
        yield 4
        IK.play(K.nom(IK, 'psychokinese_aura', 'main_tendue_psychokinese'), fps=10, loop='once')
        yield 6
        tient(ER)
        ER.pose(K.nom(ER, 'peur_tombe_a_la_renverse', 'chute_bras_ecartes'), 0, air=True)
        K.tremble(D, IK, 40, 0.8)
        vy = -2.2
        for i in range(10):                                          # il freine…
            vy *= 0.7; ER.y += vy
            hx, hy = main_de(IK); D.fx_set(fils[ER], x0=hx, y0=hy, x1=ER.x, y1=ER.y + ER.sh.stand_h * 0.45)
            yield 1
        yf = PL[ER][1] - 8
        y0 = ER.y
        for i in range(1, 41):                                       # … et remonte près des autres
            ER.y = y0 + (yf - y0) * ease(i / 40.0, 'io')
            hx, hy = main_de(IK); D.fx_set(fils[ER], x0=hx, y0=hy, x1=ER.x, y1=ER.y + ER.sh.stand_h * 0.45)
            yield 1
        ER.pose(K.nom(ER, 'regarde_en_haut_fixe', 'neutre_garde_profil'), 0, air=True)
        for a in (AS, LU, HN, ER): bob_on(a, amp=1.0)
        yield 10
        # #31 : « Sasaki, vas-y ! »
        gros(IK, taille=0.9, cote=0.34)
        K.tremble(D, IK, F.duree(31), 0.6)
        yield from F.L(31, cadre=None)
        # =============================== #32–33 : Sasaki fonce vers l'espace, traînée lumineuse
        D.mark('envol')
        gros(SA, taille=0.7, cote=0.42)
        SA.pose('propulse_vers_le_haut', 0, air=True); can_mode('haut')
        C.son('charge', 0.7, at=SA); C.son('puissance/teleportation/magie_scintille_07', 0.6, at=SA)
        yield 22
        cadre(SA.x + 30, SA.y + 70, 3.0, pousse=1.0)
        D.fx('r_onde', 18, 'under', x=SA.x, y=SA.y + 15, r=70, force=0.8, couleur='blanc')
        D.flash(4, alpha=0.35)
        C.son('souffle', 0.8, at=SA); C.son('puissance/grondements/passage_puissant_01', 0.7, at=SA); C.son('dash', 0.7, at=SA)
        D.cam.shake(3.0, 24)
        SA.play('propulse_vers_le_haut', fps=12, loop='once', air=True)
        SA.trail_n = 6; SA.trail_alpha = 0.45; SA.trail_step = 1

        def trainee(n_tot):
            px_, py_ = bouche()
            px_ -= 0; k = 0
            for i in range(n_tot):
                bx2, by2 = SA.x, SA.y + 8
                for j, c in enumerate(PCOUL):
                    off = (j - 2) * 1.6
                    tr_ = D.fx('r_trainee', 120, 'under', x=px_ + off, y=py_, x2=bx2 + off, y2=by2, l=3.6, couleur=c, alpha=0.9)
                    tr_['keep'] = True                            # survit à la coupe du plan large #33
                px_, py_ = bx2, by2
                k += 1
                yield 1
        kit.maintenant(D, trainee(70))
        y0 = SA.y
        for i in range(1, 25):
            SA.y = y0 + 520.0 * ease(i / 24.0, 'in')
            yield 1
        # #33 : la traînée monte vers la trouée du ciel ; les cinq la regardent
        gx = sum(a.x for a in cinq) / 5.0
        yb_ = min(a.y for a in cinq)
        z33 = 2.0
        cadre(gx + 10, yb_ + 0.34 * H / z33, z33, pousse=1.0)           # les cinq en bas, la traînée qui monte au-dessus
        for a in (AS, LU, HN, ER):
            a.face = 1
        D.cam.to(70, 'io', cy=yb_ + 0.40 * H / z33)
        y0 = SA.y
        for i in range(1, 47):
            SA.y = y0 + 16.0 * i
            yield 1
        SA.visible = False
        yield 24
        C.fin(); F.fin(); D.mark('fin')
        yield D.N

    D.run(main())
    mk2 = dict(D.marks)
    if not mk2.get('fin'): return D
    # ---- musique : basse sous les répliques, qui monte aux moments d'action
    g = lambda k, d=0: mk2.get(k, 0) + d
    cles = [(0, -15.0), (g('tirs', -20), -15.0), (g('tirs'), -6.0), (g('dial1', -8), -6.0), (g('dial1', 8), -12.0),
            (g('arrivee', -6), -12.0), (g('arrivee', 6), -6.0), (g('dial2', -6), -6.0), (g('dial2', 10), -12.0),
            (g('transfert', -6), -12.0), (g('transfert', 20), -8.0), (g('limite'), -6.0), (g('perte', 60), -8.0),
            (g('envol', -4), -8.0), (g('envol', 30), -2.5), (g('fin'), -3.0)]
    cles = [(max(0, f), db) for f, db in cles]
    cles.sort(key=lambda c: c[0])
    kit.musique(D, musique_composee(D.N), debut_s=0.0, db=0.0, fondu_in=0.6, fondu_out=0.6, cles=cles,
                credit=CREDIT_MUS + " — ouverture puis la boucle fournie par l'auteur (même morceau)")
    return D


def build_juste():
    """2 passes : la 1re mesure la scène, la 2e la construit à la bonne durée"""
    build.marks = {}
    D = build(130.0)
    fin = D.marks.get('fin')
    if not fin: return D
    build.marks = dict(D.marks)
    return build((fin + 12) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's35', workers=2, fondu=(6, 10))
