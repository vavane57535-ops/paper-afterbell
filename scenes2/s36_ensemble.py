"""s36 — « Ensemble » (#0–84) : la finale. Super Evan + le canon de Sasaki + l'énergie de tous contre Chronox cristal.
Espace profond (duel de rayons tenu) -> ciel (les cinq) -> cour (Darky, Chann) -> espace (le dispositif) -> souvenirs
(17 flashbacks) -> poussée finale, désintégration, écran blanc, silence, interface.

  python3 -I scenes2/s36_ensemble.py [build | png [images…]]   -> out/film2/s36.mp4
"""
import os, sys, math
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
from engine import kit, film2, combat2, decor2, render, sprites, gfx
from engine import fx as _fx
from engine.fx2 import _kf
import s33_s36_commun as K

XS, Y = 8000.0, 400.0            # la bataille (espace profond) : loin de la cour, pas de sol
CX, CY = 3000.0, 300.0           # les cinq, dans le ciel
MEM = -3000.0                    # souvenirs (décor memoire)
DVX, DVY, DVR, PLT = 2.0, 0.52, 4.5, 0.72   # dispositif sur la poitrine d'Evan : avance, hauteur (× taille), rayon ; cadre du #36
BLANC = (255, 255, 255)
NBSP = ' '


# ------------------------------------------------------------------ effet propre à la scène : Chronox se désintègre
_DZ = {}


def _blocs(nom, fr, B, seed):
    """morceaux de B×B pixels du sprite (+ position, profondeur dans la silhouette, hasard) ; mis en cache"""
    k = (nom, fr.key, B, seed)
    if k in _DZ: return _DZ[k]
    src = fr.rgba; h, w = src.shape[:2]
    rs = np.random.RandomState(seed % (2 ** 31))
    import cv2
    m = (src[..., 3] > 0).astype(np.uint8)
    dist = cv2.distanceTransform(np.pad(m, 1), cv2.DIST_L2, 3)[1:-1, 1:-1]
    dmax = max(1.0, float(dist.max()))
    out = []
    for by in range(0, h, B):
        for bx in range(0, w, B):
            t = src[by:by + B, bx:bx + B]
            if not (t[..., 3] > 0).any(): continue
            g = (bx + B / 2.0) / w                                   # 0 = bord gauche du sprite … 1 = bord droit
            prof = float(dist[by:by + B, bx:bx + B].max()) / dmax    # 0 = bord de la silhouette … 1 = cœur
            out.append(dict(by=by, bx=bx, t=t.copy(), g=g, prof=prof, r=rs.rand(), v=0.6 + 0.8 * rs.rand(), vy=rs.rand() - 0.62))
    _DZ[k] = out
    return out


@_fx.fx('s36_desint')
def _fx_desint(dst, cam, age, dur, seed, p):
    """le sprite (sheet, gk, faces, air, x, y, face) se délite en morceaux qui noircissent et s'envolent vers la droite de
    l'écran (poussés par le rayon) ; prog ⏱ 0 = intact … 1 = disparu ; front de rupture lumineux (fissures) ; tremble"""
    sh = sprites.sheet(p['sheet'])
    fr = sh.frame(p['gk'], p.get('faces'), p.get('air', False))
    u = float(_kf(p, 'prog', float(age), 0.0))
    if u >= 1.0: return
    h, w = fr.rgba.shape[:2]
    B = int(p.get('bloc', 2))
    face = p.get('face', 1)
    sens = 1 if face > 0 else -1                                     # +x écran = +x sprite si face > 0
    bl = _blocs(p['sheet'], fr, B, int(seed))
    V = 3.2 * w
    padx, pady = int(V * 0.5) + 4, int(0.25 * V) + 4
    cv_ = np.zeros((h + 2 * pady, w + 2 * padx, 4), np.uint8)
    sombre = np.array([46, 22, 70], np.float32)                     # violet presque noir (RGB)
    clair = np.array([236, 222, 255], np.float32)
    for b in bl:
        gs = b['g'] if sens > 0 else 1.0 - b['g']                    # position écran : 0 gauche (côté rayon) … 1 droite
        thr = 0.08 + 0.5 * b['r'] + 0.22 * (1.0 - gs) + 0.2 * b['prof']
        t = b['t']; e = u - thr
        if e < 0:                                                    # encore attaché ; front de rupture qui s'allume
            k = max(0.0, 1.0 - (-e) / 0.07) * 0.75
            if k > 0.01:
                t = t.copy(); c = t[..., :3].astype(np.float32); t[..., :3] = (c * (1 - k) + clair * k).astype(np.uint8)
            y0, x0 = pady + b['by'], padx + b['bx']
        else:
            a = 1.0 - e * 3.2
            if a <= 0.02: continue
            mm = min(1.0, e * 7.0)
            t = t.copy(); c = t[..., :3].astype(np.float32); t[..., :3] = (c * (1 - mm) + sombre * mm).astype(np.uint8)
            t[..., 3] = (t[..., 3].astype(np.float32) * a).astype(np.uint8)
            dxs = e * V * b['v']; dys = e * V * 0.45 * b['vy']
            x0 = padx + b['bx'] + int(round(dxs * sens)); y0 = pady + b['by'] + int(round(dys))
        th, tw = t.shape[:2]
        if x0 < 0 or y0 < 0 or x0 + tw > cv_.shape[1] or y0 + th > cv_.shape[0]: continue
        reg = cv_[y0:y0 + th, x0:x0 + tw]
        msk = t[..., 3:4] > reg[..., 3:4]
        np.copyto(reg, t, where=msk)
    am = float(p.get('tremble', 0.0)) * max(0.0, 1.0 - u)
    rs = np.random.RandomState((int(seed) * 7919 + int(float(age) * 2.0)) % (2 ** 31))
    jx, jy = (rs.rand() - 0.5) * 2 * am, (rs.rand() - 0.5) * am
    a = dict(x=float(_kf(p, 'x', float(age))) + jx, y=float(p['y']) + jy, face=face, sx=sh.scale, sy=sh.scale)
    Mx = render.actor_matrix(cam, fr, a) @ np.array([[1, 0, -padx], [0, 1, -pady], [0, 0, 1.0]])
    gfx.warp_pm(dst, gfx.tint_sprite(cv_, alpha=float(p.get('alpha', 1.0))), Mx)


@_fx.fx('s36_dispositif')
def _fx_dispositif(dst, cam, age, dur, seed, p):
    """le dispositif anti-raid porté sur la poitrine : boîtier OPAQUE en pixel art (anneau métal sombre, noyau orange) lisible
    même dans la lueur blanche du Kamehameha. p : x, y (centre, monde), r (rayon monde, 4.5), fissure 0..1 (fissures
    lumineuses qui gagnent le boîtier), vide 0..1 (le noyau s'éteint)"""
    R = float(p.get('r', 4.5)); N = int(2 * R + 3)
    fis = float(_kf(p, 'fissure', float(age), 0.0)); vide = float(_kf(p, 'vide', float(age), 0.0))
    c0 = (N - 1) / 2.0
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    d = np.hypot(xx - c0, yy - c0)
    im = np.zeros((N, N, 4), np.uint8)
    pul = 0.85 + 0.15 * math.sin(float(age) * 0.5)
    core = np.array([255, 150, 40], np.float32) * (1 - vide) + np.array([90, 60, 50], np.float32) * vide
    hot = np.array([255, 240, 180], np.float32) * (1 - vide) + np.array([120, 90, 70], np.float32) * vide
    im[d <= R + 0.5] = (20, 22, 30, 255)                                               # contour noir
    im[d <= R - 0.5] = (62, 68, 84, 255)                                               # boîtier métal
    im[(d <= R - 0.5) & (xx + yy < 2 * c0 - R * 0.6)] = (104, 112, 132, 255)           # reflet en haut à gauche
    im[d <= R * 0.62] = (*np.clip(core * pul, 0, 255).astype(np.uint8), 255)            # noyau
    im[d <= R * 0.25] = (*np.clip(hot, 0, 255).astype(np.uint8), 255)
    if fis > 0.01:                                                                     # fissures : segments qui partent du noyau
        rs = np.random.RandomState(int(seed) % (2 ** 31))
        for k in range(6):
            if fis < (k + 1) / 7.0: break
            a0 = rs.rand() * 6.283; L = R * (0.55 + 0.45 * min(1.0, fis * 1.3))
            px, py = c0, c0
            for s in range(int(L * 2)):
                a = a0 + (rs.rand() - 0.5) * 0.9
                px += 0.5 * math.cos(a); py += 0.5 * math.sin(a)
                ix, iy = int(round(px)), int(round(py))
                if 0 <= ix < N and 0 <= iy < N and im[iy, ix, 3]: im[iy, ix] = (255, 246, 210, 255)
    pm = gfx.tint_sprite(im)
    x, y = float(_kf(p, 'x', float(age))), float(_kf(p, 'y', float(age)))
    T = np.array([[1, 0, x - N / 2.0], [0, -1, y + N / 2.0], [0, 0, 1.0]])
    Mc = np.vstack([np.asarray(cam.M, np.float64)[:2], [0, 0, 1.0]])
    gfx.warp_pm(dst, pm, Mc @ T)


def _insecables(F, nums=(19,)):
    """« EVAN ! LÂCHE PAS ! » : l'espace devant « ! » / « ? » devient insécable (typographie française) pour que la coupe
    des sous-titres ne laisse jamais un « ! » seul en début de ligne ; le texte affiché reste identique. Seulement pour des
    répliques qui tiennent en un carton (le découpage en cartons compare le texte espace pour espace)."""
    for i in nums:
        b = F.b[i]
        if b.get('t') == 'rep' and isinstance(b.get('x'), str):
            b['x'] = b['x'].replace(' !', NBSP + '!').replace(' ?', NBSP + '?')


def build(duree=175.0, debut=0.0):
    D, S = kit.scene(duree, vue='r2:espace:profond', lumiere='espace')
    F = film2.Film(D, 36)
    _insecables(F)
    E = F.acteur('Evan', x=XS - 150, face=1, cle='superevan')
    X = F.acteur('Chronox', x=XS + 90, face=-1, cle='chronox2')
    SA = F.acteur('Sasaki', x=XS + 275, face=-1, cle='sasaki')
    E.y = X.y = Y; SA.y = Y + 85; SA.visible = False
    # les cinq (formes normales : ils ont tout donné), tenus en l'air par la télékinésie d'Ink
    ER = F.acteur('Erzo', x=CX - 190, face=1, cle='erzo')
    AS = F.acteur('Ashura', x=CX - 95, face=1, cle='ashura')
    IN = F.acteur('Ink', x=CX, face=1, cle='ink')
    LU = F.acteur('Luna', x=CX + 95, face=-1, cle='luna')
    HN = F.acteur('Hanane', x=CX + 190, face=-1, cle='hanane')
    cinq = (ER, AS, IN, LU, HN)
    for a, n, dy in ((ER, ('regarde_en_haut_fixe',), 0), (AS, ('regarde_en_haut',), 8), (IN, ('levitation_aura', 'levitation_calme'), 14),
                     (LU, ('regarde_en_haut_fixe', 'regarde_le_ciel_de_face'), 6), (HN, ('leve_la_tete', 'neutre_poings_sur_hanches'), -4)):
        a.y = CY + dy; a.pose(K.nom(a, *n), air=True); a.visible = False
    DK = F.acteur('Darky', x=-60, face=1, cle='darky'); DK.pose(K.nom(DK, 'poings_au_ciel_dents_serrees', 'bras_au_ciel'))
    CH = F.acteur('Chann', x=70, face=1, cle='chann'); CH.pose(K.nom(CH, 'regarde_en_haut'))
    DK.visible = CH.visible = False
    # souvenirs
    ME = kit.acteur(D, 'evan2', MEM, 1); MS = kit.acteur(D, 'sasaki', MEM, 1); MF = kit.acteur(D, 'alfa', MEM, 1)
    MT = kit.acteur(D, 'itsu', MEM, 1); MX = kit.acteur(D, 'metallix', MEM, -1)
    mem = (ME, MS, MF, MT, MX, ER, AS, IN, LU, HN, DK, CH)
    for a in (ME, MS, MF, MT, MX): a.visible = False
    mk = getattr(build, 'marks', {})

    def main():
        m, p, b = (mk.get(k, 10 ** 6) for k in ('montage', 'push', 'blanc'))
        kit.musique(D, K.MINORITY, debut_s=debut, db=-8.5, fondu_in=1.2, fondu_out=0.1,
                    cles=[(0, -8.5), (m - 40, -8.5), (m + 20, 4.5), (m + 200, 6.0), (m + 235, 9.5), (m + 390, 9.5), (m + 430, 7.0),
                          (p - 10, 7.5), (p + 50, -2.5), (b - 1, -2.5), (b + 6, -90.0)] if mk else None)
        # #38 : la musique MONTE pendant les souvenirs (au-dessus du combat) ; m+235…m+390 compense le creux du morceau (76–82 s)
        C = combat2.Combat(D, S, E, X, bornes=(XS - 3000, XS + 3000), zmin=3.2)
        C.sol = -4000.0                                              # pas de sol : rien ne « retombe », pas d'effet de sol
        K.kit_evan(C, E); K.kit_chronox(C, X); C.inscrit(SA)
        ae = K.aura(D, E, 'or', intensite=0.75)
        ax = K.aura(D, X, 'violet', sombre=True, intensite=0.9)
        sch = ('blue', 'purple')
        du = K.Duel(C, E, X, u=0.32, schemes=sch, largeur=11.0)
        C.sujets(E, X)
        C.camera(False); kit.plan_large(D, XS - 30, z=3.6, pieds=0.5, hc=Y + 20); D.cam.cy = Y + 20; D.cam.shake(1.5, 46)

        def trio(secoue=2, n=70, z=3.25):
            """plan large fixe sur les trois (Evan, Chronox, Sasaki) : trop écartés pour la caméra de combat"""
            C.camera(False)
            kit.plan_large(D, XS + 62, z=z, pieds=0.5, hc=Y + 48); D.cam.cy = Y + 48
            if secoue: D.cam.shake(secoue, n)

        def plan(a, taille=0.82, secoue=0, n=40):
            C.camera(False); kit.gros_plan(D, a, taille=taille)
            if secoue: D.cam.shake(secoue, n)

        def large(*suj):
            C.camera(True, coupe=True); C.sujets(*suj)
            D.cam.hc_base = Y + 20    # horizon de l'espace (sinon hérité d'un gros plan dans la cour : ciel étiré en traînées)

        # ================= #0–3 : Chronox repousse le Kamehameha =================
        du.vers(0.24, 70)
        yield 46
        plan(X, secoue=2, n=70)
        yield from F.L(1, cadre=None)
        plan(E, 0.85)                                                # #2 : il voudrait répondre — l'effort l'en empêche
        C.son('ambiance/coeur/battement_coeur_lent_01', 0.5, dur=2.2, fo=0.4)
        yield 34
        large(E, X)
        du.vers(0.13, 60); du.trem = 0.6                             # #3 : le rayon noir à quelques mètres de lui
        yield 64
        # ================= #4–10 : Sasaki et son canon =================
        sx, sy = SA.x, SA.y
        gx, gy = sx - 24.0, sy + 10.0
        gl = [D.fx('r_lueur', 99999, 'over', x=gx, y=gy, r=[(0, 3), (30, 24), (99999, 20)], couleur=c, intensite=0.9, sol=False)
              for c in ('rose', 'cyan')]
        K.garde_fx(gl)
        D.fx('r_etincelles', 30, 'over', x=gx, y=gy, n=24, vitesse=2.5, couleur='blanc', g=0.0, sol=None)
        C.son('tech/notifications/cloche_verre_02', 0.7, at=sx); C.son('puissance/teleportation/magie_scintille_07', 0.6, at=sx)
        trio(0)                                                      # le cadre s'ouvre vers le signal
        yield 28
        plan(X)
        yield from F.L(5, cadre=None)
        large(X, SA)                                                 # #6 : Sasaki arrive, canon chargé
        SA.warp(sx + 300, sy + 110); SA.visible = True; SA.pose(K.nom(SA, 'vol_en_avant'), 3, air=True); SA.trail_n = 5
        C.son('dash', 0.8, at=SA)
        yield from D.move(SA, x=sx, y=sy, dur=14, e='out')
        SA.trail_n = 0; SA.pose(K.nom(SA, 'vol_gants_en_avant'), 0, air=True)
        gx, gy = C._bouche(SA)
        for q in gl: D.fx_set(q, x=gx, y=gy)
        yield 8
        plan(SA, 0.8, secoue=2)
        yield from F.L(7, cadre=None, pos='cri')
        plan(X, 0.7)                                                 # #8 : Chronox l'a vu
        yield 18
        plan(SA, 0.8, secoue=3, n=60)
        sph = D.fx('r_boule', 99999, 'over', x=gx, y=gy, r=[(0, 3), (50, 10), (99999, 10)], couleur='blanc', aspire=10, eclairs=3)
        K.garde_fx(sph)
        C.son('charge', 0.8, at=SA)
        yield from F.L(9, cadre=None, pos='cri')
        # #10 : il tire — un immense rayon multicolore frappe Chronox de côté
        trio()
        tx, ty = X.x + 9.0, X.y + 20.0
        K.lache_fx(D, sph, fondu=3)
        bs = [D.fx('r_faisceau', 99999, 'over', x0=gx, y0=gy + o, x1=tx, y1=ty + o, largeur=3.4, couleur=c, pousse=4, sol=C.sol)
              for o, c in ((9.0, 'rose'), (3.0, 'jaune'), (-3.0, 'vert'), (-9.0, 'cyan'))]
        K.garde_fx(bs)
        C.son('tir', 1.0, at=SA); C.son('explosion2', 0.8, at=X)
        tir = dict(on=True)

        def gerbes():
            k = 0; cs = ('rose', 'jaune', 'cyan', 'vert')
            while tir['on']:
                D.fx('r_etincelles', 12, 'over', x=tx, y=ty, n=5, vitesse=3.0, dir=30, ouverture=120, couleur=cs[k % 4], g=0.0, sol=None)
                k += 1
                yield 5
        D.go(gerbes(), 'fx')
        yield 4
        D.fx('r_explosion', 26, 'over', x=tx, y=ty, r=26, force=0.7, couleur='blanc', debris=0, sol=C.sol)
        X.flash(3, 1.0); C.rig.coup(-1.0, -0.3, 0.7)
        # #11 : cri de douleur, son attaque vacille — Evan regagne quelques mètres
        du.jb = 3.0
        D.fx('r_cristal', 40, 'over', mode='eclats', x=tx, y=ty, n=10, force=3.0, dir=30, ouverture=100, taille=2, sol=C.sol)
        C.son('puissance/verre/glace_craque_01', 0.9, at=X)
        du.vers(0.38, 50)
        yield 54
        large(E, X)
        du.jb = 1.6; du.vers(0.47, 70)                                # #12 : les deux rayons le frappent ensemble
        yield 76
        # #13 : son aura se redéploie, ses fissures se referment
        plan(X, 0.45)
        K.lache_fx(D, ax, fondu=10)
        ax = K.aura(D, X, 'violet', sombre=True, h=X.sh.stand_h * 2.4, intensite=[(0, 0.9), (30, 1.5), (99999, 1.3)], eclairs=2)
        D.fx('r_onde', 20, 'under', x=X.x, y=X.y + 20, r=150, force=0.9, couleur='violet')
        C.son('aura', 0.9, at=X); C.son('charge', 0.6, at=X)
        du.jb = 1.0; du.vers(0.33, 60)
        yield 62
        plan(SA, 0.8, secoue=3, n=70)
        yield from F.L(14, cadre=None, pos='cri')
        # #15 : le canon surchauffe
        surch = [D.fx('r_feu', 99999, 'over', mode='braises', x=gx, y=gy, l=10, h=16, n=10),
                 D.fx('r_lueur', 99999, 'over', x=gx, y=gy, r=14, couleur='rouge', intensite=[(0, 0.0), (20, 0.9), (99999, 0.8)], sol=False)]
        K.garde_fx(surch)
        C.son('tech/bips/bip_appareil_02', 0.7, at=SA); C.son('puissance/metal/metal_tordu_01', 0.7, at=SA)
        yield 32

        # ================= #16–21 : les cinq, dans le ciel =================
        D.mark('ciel')
        decor2.pose(D, 'ciel', lumiere='crepuscule', etat='trouee')
        for a in cinq: a.visible = True
        C.camera(False)
        kit.plan_large(D, CX, z=3.6, pieds=0.5, hc=CY + 30); D.cam.cy = CY + 30
        RESP = 12                                                     # respiration entre deux encouragements
        kit.sfx(D, 'puissance/vent/vent_continu_02', 0.35, dur=sum(F.duree(i) + RESP for i in range(17, 22)) / 30.0 + 1.2, fi=0.2, fo=0.8)
        # Ils ne volent pas : la télékinésie d'Ink les tient en l'air (s35 #28–30, Erzo redevenu normal tombait et Ink l'a
        # rattrapé). Lisible à l'image : Ink au centre, tout illuminé, bras écartés ; un fil d'énergie cyan part de ses mains
        # vers chacun ; chacun porte le liseré cyan de sa télékinésie (pas de lueur sous les pieds).
        for a in (ER, AS, LU, HN): S.rim(a, '#5ff4ff', amt=1.0, light=None, halo=0.8)
        tk = K.aura(D, IN, 'cyan', intensite=0.9)
        ih = IN.sh.stand_h
        tk += [D.fx('r_faisceau', 99999, 'under', x0=IN.x + (9.0 if a.x > IN.x else -9.0), y0=IN.y + ih * 0.5, x1=a.x,
                    y1=a.y + a.sh.stand_h * 0.45, largeur=1.3, couleur='cyan', pousse=10, impact=False, eclairs=0, chaleur=0,
                    bulbe=0, sol=None) for a in (ER, AS, LU, HN)]
        # le clash, très haut au-dessus d'eux, dans la trouée du ciel : ils le regardent
        tk.append(D.fx('r_duel', 99999, 'under', xa=CX - 440, ya=CY + 112, xb=CX + 440, yb=CY + 112, u=0.46, couleur_a='or',
                       couleur_b='violet', sombre_b=True, largeur=3.2, pousse=1, sol=None))
        K.garde_fx(tk)
        bobs = [K.flotte(D, a, amp=2.0, per=58 + 7 * k) for k, a in enumerate(cinq)]
        yield 40                                                      # plan large : Ink les tient tous en l'air
        kit.gros_plan(D, ER, taille=0.74, cote=0.28)                  # puis chacun de près (fil de télékinésie dans le cadre)
        yield from F.L(17, cadre=None, pose=K.nom(ER, 'victoire_poing_leve'), pause=RESP)
        kit.gros_plan(D, LU, taille=0.72, cote=0.73)                  # elle regarde à gauche : texte à gauche
        yield from F.L(18, cadre=None, pose=K.nom(LU, 'crie_bras_leve', 'hurle_de_rage'), pause=RESP)
        kit.gros_plan(D, AS, taille=0.74, cote=0.28)                  # perso à gauche, sous-titre à droite (pas sur lui)
        yield from F.L(19, cadre=None, pose=K.nom(AS, 'colere_explose', 'poings_serres'), pause=RESP)
        kit.gros_plan(D, IN, taille=0.74, cote=0.28)
        yield from F.L(20, cadre=None, pause=RESP)
        HN.pose(K.nom(HN, 'pointe_du_doigt', 'victoire_cornes_du_diable'), air=True)   # debout, désigne Chronox (un ordre)
        kit.gros_plan(D, HN, taille=0.7, cote=0.7)                    # elle regarde à gauche : texte à gauche
        yield from F.L(21, cadre=None, pause=RESP)
        for t in bobs: t.alive = False
        K.lache_fx(D, tk, fondu=0)
        for a in cinq: a.visible = False; a.rim = None
        # ---- insert : le clash, toujours là (Chronox se régénère, le canon de Sasaki chauffe au rouge)
        D.mark('clash1')
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        trio(2, 40)
        D.fx('r_onde', 18, 'under', x=X.x, y=X.y + 20, r=110, force=0.7, couleur='violet'); C.son('aura', 0.6, at=X)
        D.fx('r_etincelles', 34, 'over', x=gx, y=gy, n=16, vitesse=2.4, dir=90, ouverture=140, couleur='rouge', g=0.0, sol=None)
        C.son('puissance/metal/metal_tordu_01', 0.5, at=SA)
        du.vers(0.30, 40)
        yield 42
        # ================= #22–25 : dans le serveur =================
        D.mark('cour')
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        DK.visible = CH.visible = True
        kit.gros_plan(D, DK, taille=0.7, cote=0.27)
        yield from F.L(23, cadre=None, geste=K.nom(DK, 'crie_poings_leves', 'crie_bras_ouverts'), maxw=900, pause=RESP)
        kit.gros_plan(D, CH, taille=0.8)                              # #24 : Chann surveille les mesures
        F.info('Réserve restante', '31 %.', style='alerte', pos='hd', dur=70); kit.sfx(D, 'tech/bips/bip_appareil_01', 0.6)
        yield 44
        CH.pose(K.nom(CH, 'triste', 'gene', 'neutre'))
        yield from F.L(25, cadre=None)
        DK.visible = CH.visible = False
        # ================= #26–37 : le dispositif =================
        D.mark('reserve')
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        large(E, X)                                                   # insert : la réserve baisse, le rayon noir regagne du terrain
        du.vers(0.26, 40)
        yield 38
        # le dispositif anti-raid (noyau orange, comme en s28) devant sa poitrine : un filet d'énergie le relie à ses mains
        he = E.sh.stand_h
        dvx, dvy = E.x + E.face * DVX, E.y + he * DVY                  # sur la poitrine, au-dessus de la lueur du rayon
        bx_, by_ = C._bouche(E)
        dev = [D.fx('r_lueur', 99999, 'over', x=dvx, y=dvy, r=9.0, couleur='orange', intensite=0.75, sol=False, pulsation=0.5),
               D.fx('s36_dispositif', 99999, 'over', x=dvx, y=dvy, r=DVR)]               # boîtier opaque (lisible dans le rayon)
        flux = D.fx('r_eclair', 99999, 'over', x=dvx, y=dvy, x2=bx_, y2=by_, couleur='or', branches=1, epaisseur=0.3, alpha=0.8)
        K.garde_fx(dev, flux)
        plan(E, 0.85)                                                 # #26 : il regarde son dispositif
        yield 16
        d = F.carte(27, style='alerte', pos='hd', son='tech/bips/bip_appareil_03')
        yield d - 24
        yield from F.L(29, cadre=None)
        plan(SA, 0.8, secoue=2, n=36)                                 # insert : le canon de Sasaki surchauffe
        D.fx('r_etincelles', 30, 'over', x=gx, y=gy, n=14, vitesse=2.2, dir=100, ouverture=120, couleur='rouge', g=0.0, sol=None)
        D.fx('r_feu', 34, 'over', mode='braises', x=gx, y=gy, l=8, h=14, n=8)
        C.son('tech/bips/bip_appareil_02', 0.5, at=SA)
        yield 36
        plan(E, 0.85)
        kit.sfx(D, 'tech/clavier/bouton_interface_04', 0.6)           # #30–32 : l'interface du projet, une option
        n31 = 34 + 70 + F.duree(34)
        F.info('Option', F.texte(31), style='info', pos='hd', dur=n31, slot=0)
        yield 34
        F.carte(32, style='alerte', pos='hd', slot=1, dur=n31 - 34)
        yield 30
        large(E, X)                                                   # insert : le clash tient toujours (l'interface reste affichée)
        yield 30
        plan(E, 0.85)                                                 # #33 : retour sur lui
        yield 10
        yield from F.L(34, cadre=None)
        kit.sfx(D, 'tech/clavier/bouton_interface_09', 0.8); kit.sfx(D, 'tech/notifications/cloche_verre_03', 0.6)   # #35 : il valide
        F.info('Option', F.texte(31), style='ok', pos='hd', dur=46)
        yield 24
        # #36 : le dispositif se fissure (fissures lumineuses), toute l'énergie passe dans ses bras
        C.camera(False); kit.gros_plan(D, E, taille=PLT, cote=0.4, tete=0.14); D.cam.shake(2, 30)   # buste + dispositif dans le cadre
        C.son('puissance/verre/glace_craque_02', 0.9, at=E); C.son('puissance/electricite/decharge_tesla_01', 0.8, at=E)
        D.fx('flash', 6, 'screen', color=(255, 236, 190), alpha=0.35, curve='out')
        crk = D.fx('r_eclair', 99999, 'over', x=dvx, y=dvy, r=DVR * 2.6, n=5, couleur='blanc', epaisseur=0.3, rythme=3)
        D.fx('r_cristal', 34, 'over', mode='eclats', x=dvx, y=dvy, n=7, force=1.4, dir=90, ouverture=170, taille=1, sol=C.sol, lueur='or')
        K.lache_fx(D, dev[1], fondu=0)                                # redessiné PAR-DESSUS les arcs : les fissures gagnent le boîtier
        dev[1] = D.fx('s36_dispositif', 99999, 'over', x=dvx, y=dvy, r=DVR, fissure=[(0, 0.0), (24, 1.0), (10 ** 6, 1.0)])
        K.garde_fx(dev[1]); D.fx_set(dev[0], couleur='or', intensite=1.0)
        K.lache_fx(D, flux, fondu=0)
        flux = D.fx('r_faisceau', 99999, 'over', x0=dvx, y0=dvy, x1=bx_, y1=by_, largeur=2.0, couleur='or', pousse=4, impact=False,
                    eclairs=1, chaleur=0, bulbe=0, sol=None)
        K.garde_fx(crk, flux)
        yield 32
        trio()
        D.fx('r_eclair', 40, 'over', attach=E, off=(6, 18), r=22, n=6, couleur='or')
        D.fx('r_etincelles', 30, 'over', x=E.x + 4, y=E.y + 16, n=20, vitesse=3.0, couleur='or', g=0.0, sol=None)
        K.lache_fx(D, ae, fondu=8)
        ae = K.aura(D, E, 'or', h=E.sh.stand_h * 2.3, intensite=[(0, 0.8), (30, 1.4), (99999, 1.2)], eclairs=2)
        du.vers(0.30, 45)
        yield 46
        # #37–38 : le temps semble ralentir
        plan(E, 0.9)
        C.son('puissance/charge/descente_puissance_03', 0.7); C.son('ambiance/coeur/battement_coeur_lent_01', 0.7, dur=3.0, fo=0.5)
        yield 44
        D.fx('flash', 9, 'screen', color=BLANC, alpha=0.85, curve='in')
        yield 8
        du.stop(fondu=0)

        # ================= #39–55 : les souvenirs (17 × 1,4 s) =================
        D.mark('montage')

        def vig(decor, lum, etat, x0, qui, n=42, z=None, jeu=None):
            for a in mem: a.visible = False
            decor2.pose(D, decor, lumiere=lum, etat=etat)
            xs = []
            for a, dx, face, quoi in qui:
                a.warp(x0 + dx, 0.0); a.face = face; a.visible = True; a.alpha = 1.0; a.trail_n = 0
                if isinstance(quoi, tuple): a.play(K.nom(a, quoi[0]), fps=quoi[1], loop='once', air=False)
                else: a.pose(K.nom(a, *quoi.split('|')), air=False)
                xs.append(x0 + dx)
            cx = (min(xs) + max(xs)) / 2.0
            kit.plan_large(D, cx, z=z or min(5.2, 1920 * 0.6 / (max(xs) - min(xs) + 110.0)), pieds=0.76)
            D.cam.to(n, 'io', cx=cx + 5.0)
            D.fx('flash', 8, 'screen', color=BLANC, alpha=0.55, curve='out')
            if jeu: kit.maintenant(D, jeu(x0), 'fx')
            yield n

        def j_rp(x0):
            DK.play('marche_chapeau_canne', fps=8, loop='loop')
            yield from D.move(DK, x=DK.x + 34, dur=40)

        def j_spar(x0):
            yield 18
            ME.pose('pret_poings')

        def j_tp(x0):
            yield 6
            AS.play('chaos_control_disparition_sol', fps=14, loop='once')
            D.fx('r_teleport', 12, 'over', x=AS.x, y=0, h=36, couleur='chaos', sens=1); C.son('tp_out', 0.5, at=AS)
            yield 9
            AS.warp(x0 + 40, 0.0)
            AS.play('chaos_control_reapparition_sol', fps=14, loop='once')
            D.fx('r_teleport', 12, 'over', x=AS.x, y=0, h=36, couleur='chaos', sens=-1); C.son('tp_in', 0.5, at=AS)
            yield 9
            AS.pose('bras_croises')

        def j_raid(x0):
            for dx in (-95, 105):
                D.fx('r_explosion', 40, 'under', x=x0 + dx, y=26, r=20, force=0.6)
                kit.sfx(D, 'puissance/explosions/explosion_lointaine_01', 0.4)
                yield 16

        def j_repare(x0):
            kit.sfx(D, 'tech/clavier/bouton_interface_06', 0.4)
            for k in range(3):
                D.fx('r_etincelles', 12, 'over', x=MS.x + 10 * MS.face, y=16, n=6, vitesse=2.0, couleur='cyan', sol=0)
                yield 12

        def j_protege(x0):
            D.fx('r_lueur', 40, 'over', x=CH.x, y=18, r=[(0, 6), (30, 30)], couleur='vert', intensite=0.8, sol=False)
            D.fx('r_onde', 30, 'under', x=CH.x, y=16, r=80, force=0.5, couleur='vert')
            kit.sfx(D, 'puissance/teleportation/magie_resonance_01', 0.4, dur=1.3, fo=0.4)
            yield 1

        def j_tk(x0):
            for a, h in ((ER, 52.0), (HN, 70.0)):
                a.warp(a.x, h); a.air = True
                D.fx('r_aura', 42, 'under', attach=a, h=a.sh.stand_h * 1.5, l=a.sh.stand_h * 0.5, couleur='cyan', intensite=0.7, etincelles=2)
                D.go(D.move(a, y=h - 20, dur=38), 'fx')
            kit.sfx(D, 'puissance/teleportation/magie_resonance_02', 0.4, dur=1.3, fo=0.4)
            yield 1

        J, N_ = 'jour', 'normal'
        for v in (
            ('cour', 'aube', N_, 0, [(ME, -34, 1, ('s_etire', 9)), (IN, 34, -1, 'neutre')]),                                         # 39
            ('reunion', 'int_jour', N_, 0, [(ME, -100, 1, ('leve_l_index_explique', 6)), (AS, -10, -1, 'bras_croises'),         # 40 : devant
                                (LU, 45, -1, 'neutre_bras_croises'), (ER, 100, -1, 'neutre_3_4_calme|neutre_garde_profil')]),   # l'écran géant
            ('reunion', 'int_soir', N_, 0, [(ME, -115, 1, ('nerveux_goutte_proteste', 10)), (LU, -55, -1, 'hurle_de_rage'),
                                (AS, 10, -1, 'yeux_fermes_tete_basse|bras_croises'), (IN, 65, -1, 'bras_croises'),
                                (ER, 120, -1, ('gene_puis_facepalm', 12))]),                                                        # 41
            ('reunion', 'int_soir', N_, 0, [(ME, -80, 1, 'assis_sol'), (LU, -28, 1, 'assise_jambes_tendues'),
                                            (MS, 28, -1, 'assis_detendu'), (DK, 88, -1, 'assis_poings_leves|assis_par_terre')]),    # 42
            ('cour', 'dore', N_, 0, [(HN, -70, 1, 'victoire_cornes_du_diable'), (DK, -10, 1, 'neutre'), (CH, 80, -1, 'joie_face')],
             42, None, j_rp),                                                                                                       # 43
            ('cour', J, N_, 0, [(ME, -32, 1, ('shadow_boxing_impatient', 10)), (ER, 32, -1, 'neutre_garde_profil')], 42, None, j_spar),  # 44
            ('cour', J, N_, 0, [(AS, -80, 1, 'neutre'), (LU, 110, -1, 'facepalm')], 42, None, j_tp),                                # 45
            ('cour', 'crepuscule', N_, 0, [(DK, 0, 1, 'assis_par_terre')], 42, 4.6, j_raid),                                        # 46
            ('ecole_int', 'int_cyan', 'salle', 0, [(MS, 340, 1, ('accroupi_main_levee', 8))], 42, 4.6, j_repare),                  # 47 relais
            ('ecole_int', 'int_neon', 'salle', 0, [(CH, -40, 1, ('tient_emeraude', 10))], 42, 4.6, j_protege),                     # 48 caisson
            ('cour', J, N_, 0, [(LU, -36, 1, ('engueule_en_pointant', 8)), (ME, 36, -1, ('gene_main_derriere_tete', 8))]),          # 49
            ('cour', 'crepuscule', N_, 0, [(IN, -90, 1, ('psychokinese_tend_la_main', 8)), (ER, 30, -1, 'chute_bras_ecartes'),
                                           (HN, 95, -1, 'bras_ecartes_paumes_ouvertes')], 42, None, j_tk),                         # 50
            ('memoire', 'espace', N_, MEM, [(LU, -115, 1, 'rire_tete_renversee'), (ME, -60, 1, 'rire'), (MT, 0, 1, 'neutre'),
                                (MS, 55, -1, 'de_face_joie|saute_de_joie'), (DK, 115, -1, 'rire_fixe'), (CH, 165, -1, 'joie_face')]),  # 51
            ('memoire', 'espace', N_, MEM, [(ME, -50, 1, 'rire'), (MF, 0, -1, ('rire', 6)), (AS, 50, -1, 'neutre_tete_haute')]),    # 52
            ('cour', 'dore', N_, 0, [(ME, -138, 1, 'v_victoire'), (ER, -92, 1, 'victoire_poing_leve'), (HN, -46, 1, 'victoire_cornes_du_diable'),
                                     (MS, 0, 1, 'victoire_poing_en_l_air'), (CH, 46, -1, 'victoire|joie_face'),
                                     (LU, 92, -1, 'rire_tete_renversee'), (AS, 138, -1, 'bras_croises')]),                          # 53
            ('cour', 'rouge', N_, 0, [(ME, -60, 1, 'garde|pret_poings'), (MX, 60, -1, 'menace_griffes')]),                          # 54
            ('cour', 'crepuscule', N_, 0, [(ER, -200, 1, 'neutre_garde_profil'), (IN, -160, 1, 'pret_au_combat|neutre'), (LU, -120, 1, 'en_garde'),
                                           (AS, -80, 1, 'garde_prete'), (ME, -40, 1, 'pret_poings'), (MX, 80, -1, 'bras_croises')]),  # 55
        ):
            yield from vig(*v)
        for a in mem: a.visible = False

        # ================= #56–70 : la poussée finale =================
        D.mark('push')
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        du = K.Duel(C, E, X, u=0.30, schemes=sch, largeur=11.0)
        mv = list(dev)                                                # le dispositif reste dessiné PAR-DESSUS ce nouveau rayon
        D.fxs[:] = [e for e in D.fxs if all(e is not q for q in mv)] + mv   # (ordre d'affichage = ordre de la liste)
        plan(X, 0.8)                                                  # #56 : retour sur Chronox
        D.fx('flash', 8, 'screen', color=BLANC, alpha=0.7, curve='out')
        yield 36
        plan(E, 0.9)                                                  # #57 : Evan ouvre les yeux
        yield 28
        D.fx('r_onde', 16, 'over', x=E.x, y=E.y + 18, r=90, force=0.8, couleur='or'); C.son('aura', 0.9, at=E)
        yield 12
        D.cam.shake(4, 80)
        yield from F.L(58, cadre=None, pos='cri')
        # #59 : il pousse TOUTE l'énergie du dispositif dans son Kamehameha : vu de près, le noyau se vide d'un coup et le
        # boîtier fissuré vole en éclats sur sa poitrine (« destruction définitive du dispositif », l'option validée au #35)
        a_ = D.now_s() - dev[1].get('t0s', dev[1]['t0'])
        D.fx_set(dev[1], vide=[(a_, 0.0), (a_ + 12, 1.0), (10 ** 6, 1.0)]); D.fx_set(dev[0], couleur='blanc', intensite=1.3)
        C.son('puissance/verre/glace_craque_01', 0.9, at=E); C.son('puissance/charge/descente_puissance_03', 0.6, at=E)
        yield 14
        K.lache_fx(D, dev, crk, flux, fondu=0)
        D.fx('flash', 5, 'screen', color=(255, 236, 190), alpha=0.4, curve='out')
        D.fx('r_explosion', 18, 'over', x=dvx, y=dvy, r=10, force=0.6, couleur='or', debris=0, sol=C.sol)
        D.fx('r_debris', 46, 'over', x=dvx, y=dvy, n=7, force=1.8, dir=90, ouverture=300, g=0.04, sol=C.sol, matiere='metal', taille=1.8)
        D.fx('r_cristal', 34, 'over', mode='eclats', x=dvx, y=dvy, n=8, force=1.8, dir=90, ouverture=300, taille=1, sol=C.sol, lueur='or')
        C.son('puissance/metal/metal_tordu_03', 0.8, at=E); C.son('explosion1', 0.6, at=E)
        yield 18
        # #60 : la puissance du rayon augmente brutalement
        trio()
        D.fx('r_explosion', 22, 'over', x=dvx, y=dvy, r=12, force=0.6, couleur='or', debris=0, sol=C.sol)
        du.puissance(1.6); du.trem = 0.9
        K.lache_fx(D, ae, fondu=4)
        ae = K.aura(D, E, 'or', h=E.sh.stand_h * 3.0, intensite=1.5, eclairs=3) + K.aura(D, E, 'bleu', h=E.sh.stand_h * 2.0, intensite=0.8)
        D.fx('r_onde', 22, 'under', x=E.x, y=E.y + 18, r=220, force=1.0, couleur='or')
        C.son('explosion2', 0.9, at=E); C.son('onde', 0.9, at=E)
        decor2.lumiere(D, E.x, E.y + 18, '#ffe9a0', 1.0, 300, 30)
        du.vers(0.56, 44)
        yield 50
        plan(SA, 0.8, secoue=3)                                       # #61–63
        C.son('tech/bips/bip_appareil_02', 0.6, at=SA)
        yield from F.L(62, cadre=None, pos='cri')
        plan(E, 0.85, secoue=3)
        yield from F.L(63, cadre=None, pos='cri')
        # #64 : Sasaki vide son canon, des pièces s'en détachent (vu de près, puis de loin)
        plan(SA, 0.8, secoue=4, n=40)
        for q in bs: D.fx_set(q, largeur=5.5)
        for k in range(3):
            D.fx('r_debris', 70, 'over', x=gx + 3.0 * SA.face * -1, y=gy + 3 - 3 * k, n=1, force=1.3 + 0.4 * k, dir=70 + 35 * k,
                 ouverture=20, g=0.04, sol=C.sol, matiere='metal', taille=2.6, delay=7 * k)
            C.son('puissance/metal/metal_tordu_0%d' % (1 + 2 * (k % 2)), 0.6, at=SA, f=D.f + 7 * k)
        D.fx('r_explosion', 20, 'over', x=gx, y=gy, r=7, force=0.5, couleur='blanc', debris=0, sol=C.sol)
        C.son('explosion1', 0.7, at=SA)
        yield 32
        trio()
        D.fx('r_debris', 60, 'over', x=gx + 6, y=gy, n=6, force=3.0, dir=30, ouverture=140, g=0.0, sol=C.sol, matiere='metal', taille=3)
        D.fx('r_explosion', 24, 'over', x=gx, y=gy, r=16, force=0.6, couleur='blanc', debris=0, sol=C.sol)
        C.son('puissance/metal/metal_tordu_03', 0.9, at=SA)
        du.vers(0.68, 40)
        yield 30
        # #65 : Chronox perd le contrôle, son rayon noir se fissure
        large(E, X)
        px, py = du.choc()
        D.fx('r_eclair', 46, 'over', x=X.x - 24, y=py, x2=px + 30, y2=py, couleur='blanc', branches=3)
        C.son('puissance/verre/glace_craque_01', 0.9, at=X)
        du.jb = 2.5; du.vers(0.80, 50)
        yield 44
        plan(X, 0.8, secoue=4)
        yield from F.L(66, cadre=None, pos='cri')
        # #67 : il veut encore monter en puissance — l'attaque combinée traverse son aura
        large(E, X)
        K.lache_fx(D, ax, fondu=3)
        ax = K.aura(D, X, 'violet', sombre=True, h=X.sh.stand_h * 3.0, intensite=[(0, 1.2), (14, 1.8), (30, 0.5), (99999, 0.35)], eclairs=3)
        C.son('aura', 1.0, at=X)
        yield 16
        D.fx('r_onde', 18, 'over', x=X.x, y=X.y + 20, r=130, force=1.0, couleur='blanc'); C.son('coup4', 0.9, at=X); X.flash(3, 1.0)
        du.vers(0.88, 30)
        yield 22
        plan(X, 0.8, secoue=4, n=70)
        yield from F.L(68, cadre=None, pos='haut')                   # en haut, sur le noir de l'espace (pas sur le halo blanc)
        plan(E, 0.85, secoue=5, n=60)
        yield from F.L(70, cadre=None, pos='cri')
        # ================= #71–76 : le rayon noir cède — Chronox se désintègre =================
        D.mark('final')
        trio(4, 60)
        du.vers(0.985, 12); du.trem = 1.2
        yield 12
        du.stop(fondu=0)
        ex, ey = C._bouche(E)
        kame = [D.fx('r_faisceau', 99999, 'over', x0=ex, y0=ey, x1=XS + 1500, y1=ey, largeur=l, couleur=c, pousse=5, sol=C.sol, impact=False)
                for l, c in ((24.0, 'or'), (15.0, 'bleu'))]
        K.garde_fx(kame)
        K.tremble(D, E, 400, 0.6)
        X.look(E); X.pose(K.nom(X, 'douleur'), air=True)
        D.fx('r_explosion', 30, 'over', x=X.x, y=X.y + 20, r=40, force=1.0, couleur='bleu', debris=0, sol=C.sol)
        rayon = C.son('rayon', 0.9, at=E, dur=14.0, fo=0.4)
        C.son('explosion3', 1.0, at=X); C.son('onde', 0.9)
        C.rig.coup(1.0, 0.0, 1.0)
        C.ralenti('fort!')                                            # LE coup décisif du film : le seul ralenti de la scène
        yield 22
        # #72–73 : plan moyen sur Chronox cristal ; les rayons passent DERRIÈRE lui (contre-jour) : on le voit se déliter
        # en morceaux qui noircissent et s'envolent (effet « s36_desint » défini en tête de fichier), particules sombres
        n73, n75 = F.duree(73), F.duree(75)
        N1 = 14 + n73 + 4                                             # durée du plan #73
        N2 = N1 + 22 + n75 + 6                                        # + plan #74–75
        tir['on'] = False
        C.camera(False)
        X.jit = 0.0
        kit.gros_plan(D, X, taille=0.56, cote=0.36, tete=0.12)
        D.cam.shake(2, 50)
        for q in kame + bs: q['layer'] = 'under'
        D.fx_set(kame[0], largeur=10.0); D.fx_set(kame[1], largeur=6.0)
        for q in bs: D.fx_set(q, largeur=1.8)
        K.lache_fx(D, ax, fondu=N1)
        X.visible = False
        pos = [X.x]
        dz = D.fx('s36_desint', N2 + 80, 'over', sheet=X.char, gk=X.gk, faces=X.faces, air=X.air, x=X.x, y=X.y, face=X.face,
                  prog=[(0, 0.0), (N1, 0.32), (N2, 0.66), (N2 + 30, 1.0)], tremble=1.4)   # encore à moitié là pendant #75
        K.garde_fx(dz)

        def poussiere(n):
            for i in range(n):
                xx = pos[0]
                if i % 3 == 0:
                    D.fx('r_etincelles', 30, 'over', x=xx - 8 + (i * 11) % 18, y=X.y + 6 + (i * 7) % 28, n=3, vitesse=3.5, dir=0,
                         ouverture=40, couleur='sombre', g=0.0, sol=None)
                if i % 10 == 0:
                    D.fx('r_ombre', 40, 'over', mode='fumee', x=xx + 4, y=X.y + 10 + (i * 5) % 20, n=4, taille=4, dir=10, ouverture=40,
                         vitesse=1.6, alpha=0.55)
                if i % 16 == 0:
                    D.fx('r_cristal', 40, 'over', mode='eclats', x=xx, y=X.y + 18, n=4, force=2.6, dir=0, ouverture=60, taille=1, sol=C.sol)
                if i % 24 == 0: C.son('puissance/verre/glace_craque_0%d' % (1 + (i // 24) % 2), 0.55, at=X)
                yield 1
        D.go(poussiere(N2 + 26), 'fx')
        yield 14
        yield from F.L(73, cadre=None, pos='cri')
        yield 4
        # #74–75 : plus près ; l'écran se remplit progressivement de lumière ; il continue de se défaire
        kit.gros_plan(D, X, taille=0.66, cote=0.42, tete=0.1)
        D.cam.shake(3, 60)
        lum = D.fx('flash', 22 + n75 + 6 + 34, 'screen', color=(255, 252, 240), alpha=0.62, curve='in'); K.garde_fx(lum)
        yield 22
        F.bg(75, pos='cri')
        yield n75 + 6
        # #76 : plan large : le Kamehameha emporte ses derniers morceaux loin de tous les serveurs ; explosion silencieuse
        K.lache_fx(D, bs, surch, gl, fondu=6)
        for q in kame: q['layer'] = 'over'
        D.fx_set(kame[0], largeur=24.0); D.fx_set(kame[1], largeur=15.0)
        C.camera(False)
        kit.plan_large(D, XS + 110, z=3.2, pieds=0.5, hc=Y + 45); D.cam.cy = Y + 45
        x0 = X.x

        def emporte():
            for i in range(25):
                pos[0] = x0 + 560.0 * (i / 24.0) ** 2
                D.fx_set(dz, x=pos[0])
                yield 1
        D.go(emporte(), 'fx')
        yield 26
        D.fx('r_explosion', 50, 'over', x=XS + 385, y=Y + 22, r=170, force=1.0, couleur='blanc', debris=0, sol=C.sol)
        D.fx('r_onde', 34, 'under', x=XS + 385, y=Y + 22, r=520, force=1.0, couleur='blanc')
        yield 8
        # ================= #77–84 : écran blanc (≈ 1,8 s plein cadre, puis fondu vers les étoiles), la musique s'interrompt,
        # silence, l'interface =================
        D.mark('blanc')
        wh = [D.fx('flash', 7, 'screen', color=BLANC, alpha=1.0, curve='in'),
              D.fx('flash', 46, 'screen', color=BLANC, alpha=1.0, curve='hold', delay=7),
              D.fx('flash', 30, 'screen', color=BLANC, alpha=1.0, curve='out', pow=1.2, delay=53)]
        K.garde_fx(wh)
        if isinstance(rayon, dict) and D.f < rayon['f'] + rayon.get('dur', 0.0) * 30:   # le son du rayon s'éteint dans le blanc
            rayon['dur'] = max(0.2, (D.f - rayon['f']) / 30.0 + 0.3); rayon['fo'] = 0.3
        yield 9
        K.lache_fx(D, kame, ae, ax, lum, dz, fondu=0)
        C.fin()
        E.jit = 0.0; E.pose(K.nom(E, 'epuise', 'vol_immobile'), air=True); SA.pose(K.nom(SA, 'vol_fatigue', 'vol_neutre'), 0, air=True)
        K.aura(D, E, 'or', intensite=0.3)
        kit.plan_large(D, XS + 62, z=3.25, pieds=0.5, hc=Y + 48); D.cam.cy = Y + 48
        yield 125                                                     # plusieurs secondes de silence total
        for k, i in enumerate((81, 82, 83, 84)):
            F.info('', F.texte(i), style='ok' if i == 84 else 'info', pos='centre', dur=(4 - k) * 54 + 80, slot=k - 1.5)
            kit.sfx(D, 'tech/clavier/bouton_interface_0%d' % (2 + k), 0.3)
            yield 54
        yield 76
        F.fin(); D.mark('fin')
        yield D.N

    D.run(main())
    return D


def build_juste():
    """2 passes : la 1re mesure (durée, images des temps forts), la 2e cale la musique : l'écran blanc tombe sur la fin du
    grand final de « Heroic Minority » (≈ 122,6 s), donc la montée couvre les souvenirs et la poussée finale"""
    build.marks = {}
    D = build(175.0, 0.0)
    fin, b = D.marks.get('fin'), D.marks.get('blanc')
    if not fin or not b: return D
    build.marks = dict(D.marks)
    return build((fin + 20) / 30.0, max(0.0, 122.6 - b / 30.0))


if __name__ == '__main__':
    film2.run(build_juste, 's36', workers=2, fondu=(10, 24))
