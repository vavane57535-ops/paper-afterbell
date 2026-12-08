"""s14 « Ce qu'est réellement un fondateur » (film 2, acte III) — battements #0 à #29. Scène de DIALOGUE (contemplative).

Le sommet de la montagne du Maître (décor `sommet`, lumière `dore` : après-midi doré, vent), au-dessus de la mer de nuages ;
les serveurs flottent dans l'espace Discord. Evan et le Maître.
  #0–1   plan d'ensemble du sommet et des serveurs ; ils arrivent à pied ; de dos, face à la vue, le vent (herbes, drapeau).
  #2–7   questions / réponses en plans rapprochés alternés (champ / contrechamp du Maître, gros plans portraits d'Evan) ;
         #7 (long) : Evan baisse la tête, contrechamp du Maître qui écoute.
  #8     le Maître va jusqu'à la PIERRE PLATE (x −300) et s'y assoit (pose « genou_a_terre », faute de pose assise).
  #9–15  questions / réponses (Maître assis, Evan debout).
  #16–19 inserts au sol (plongée) : la pointe d'un bâton (effet « s14_baton » dessiné ici, synchronisé avec le sillon
         `decor2_lieu_sommet.dessine`) trace le grand cercle (#16), puis les six petits cercles (#18), tracé progressif ;
         #17 et #19 dits sur les inserts et sur le Maître qui regarde son dessin.
  #20–27 fin du dialogue ; silences de #22 (Evan réfléchit) et #26 (aucune réponse).
  #28    le Maître se relève (debout sur la pierre) ; #29 ; plan large final, la caméra s'éloigne.
Musique : 07_flashback_nostalgique/forget_me_not.ogg très bas sous les répliques + vent réel (BigSoundBank / OpenGameArt).

  python3 -I scenes2/s14_vrai_fondateur.py build | png [images…] | (rien) -> out/film2/s14.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, look2, gfx
from engine import decor2_lieu_sommet as SM
from engine.fx import fx
from engine.gfx import W, H, hexc
from engine.decor2 import DCAM

NOM = 's14'
MP3 = 'assets/music/libres/07_flashback_nostalgique/forget_me_not.ogg'
XM, XE = -232.0, -118.0           # places debout du Maître et d'Evan (le dessin du Maître sera entre eux : x −195)
AX, AY, AD = SM.ASSIS             # le Maître assis sur la pierre plate (−300, 13, 9)
AVANCE = 14                       # le bâton apparaît (soulevé, lueur) 14 images avant de toucher la terre


# ================================================================================================ le bâton (effet)
def _pointe(cer, age):
    """position (x, y, d) de la pointe du bâton à l'âge `age` : sur le cercle en cours (même horaire que le sillon
    'sommet_trait'), levée en arc entre deux cercles, posée puis relevée avant / après"""
    if not cer: return None
    def sur(c, u):
        cx, cv, R = c[0], c[1], c[2]
        a = -math.pi / 2 + 6.2832 * float(np.clip(u, 0, 1))
        return cx + R * math.cos(a), cv + R * math.sin(a)
    t0 = cer[0][3]
    if age < t0:
        x, d = sur(cer[0], 0.0)
        return x, 7.0 * float(np.clip((t0 - age) / 10.0, 0, 1)), d
    for i, c in enumerate(cer):
        if c[3] <= age <= c[4]:
            x, d = sur(c, (age - c[3]) / max(1e-3, c[4] - c[3]))
            return x, 0.0, d
        if i + 1 < len(cer) and c[4] < age < cer[i + 1][3]:
            s = (age - c[4]) / max(1e-3, cer[i + 1][3] - c[4]); s = s * s * (3 - 2 * s)
            xa, da = sur(c, 1.0); xb, db = sur(cer[i + 1], 0.0)
            return xa + (xb - xa) * s, 4.5 * math.sin(math.pi * s), da + (db - da) * s
    x, d = sur(cer[-1], 1.0)
    return x, 7.0 * float(np.clip((age - cer[-1][4]) / 14.0, 0, 1)), d


@fx('s14_baton')
def _baton(dst, cam, age, dur, seed, p):
    """bâton de bois tenu par la PSYCHOKINÉSIE du Maître (lueur or pâle, comme son aura) : il flotte, incliné, et sa pointe
    trace le dessin dans la terre (même horaire que le sillon 'sommet_trait') ; ombre portée au sol dans le sens de la lumière
    du lieu (même cisaillement que les ombres des persos) ; grains de terre soulevés à la pointe, paillettes d'or"""
    T = _pointe(p.get('cercles', ()), age)
    if T is None: return
    al = float(np.clip((dur - age) / 10.0, 0, 1)) * float(np.clip((age + 1) / 6.0, 0, 1))
    if al <= 0.01: return
    pt = SM._proj(cam)
    v = np.array([-0.42 + 0.06 * math.sin(age * 0.13 + 1.0), 0.86, 0.30 + 0.05 * math.sin(age * 0.09)], float)
    v /= np.linalg.norm(v)
    L = float(p.get('long', 27.0))
    B = (T[0] + v[0] * L, T[1] + v[1] * L, T[2] + v[2] * L)
    X0, Y0, k0 = pt(T[0], T[1], T[2]); X1, Y1, k1 = pt(*B)
    X0, Y0, k0, X1, Y1, k1 = float(X0), float(Y0), float(k0), float(X1), float(Y1), float(k1)
    dx, dy = X1 - X0, Y1 - Y0; n = math.hypot(dx, dy)
    if n < 2: return
    nx, ny = -dy / n, dx / n
    w0, w1 = 0.62 * k0, 0.80 * k1                                    # demi-épaisseurs : plus fin à la pointe
    shear, flat = p.get('ombre', (0.5, 0.25))
    Gs = []                                                          # ombre portée : points projetés au sol puis cisaillés
    for u in np.linspace(0.0, 1.0, 6):
        P = (T[0] + (B[0] - T[0]) * u, T[1] + (B[1] - T[1]) * u, T[2] + (B[2] - T[2]) * u)
        Xs, Ys, _ = pt(*P); _, gy, _ = pt(P[0], 0.0, P[2])
        Xs, Ys, gy = float(Xs), float(Ys), float(gy)
        Gs.append((Xs - shear * (Ys - gy), gy + flat * (Ys - gy)))
    gfx.line_mask_draw(dst, [np.array(Gs, np.float32)], (22, 30, 40), width=max(2.0, 1.2 * k0), alpha=0.30 * al,
                       blur=max(1.0, 0.5 * k0), additive=False)
    seg = np.array([(X0, Y0), (X1, Y1)], np.float32)
    gold = hexc('#ffd36e')
    gfx.line_mask_draw(dst, [seg], gold, width=max(3.0, 2.6 * k0), alpha=0.30 * al, blur=max(2.0, 1.4 * k0), additive=True)
    quad = lambda e0, e1: np.array([(X0 + nx * e0, Y0 + ny * e0), (X1 + nx * e1, Y1 + ny * e1),
                                     (X1 - nx * e1, Y1 - ny * e1), (X0 - nx * e0, Y0 - ny * e0)], np.float32)
    gfx.fill_poly(dst, quad(w0 + 1.6, w1 + 1.8), hexc('#20140b'), 0.95 * al)                # contour sombre
    gfx.fill_poly(dst, quad(w0, w1), hexc(p.get('bois', '#94683e')), al)                   # bois
    hl = np.array([(X0 + nx * w0 * 0.45, Y0 + ny * w0 * 0.45), (X1 + nx * w1 * 0.45, Y1 + ny * w1 * 0.45)], np.float32)
    gfx.line_mask_draw(dst, [hl], hexc('#e8c088'), width=max(1.0, 0.22 * (k0 + k1)), alpha=0.6 * al, blur=0.6, additive=False)
    for u in (0.3, 0.64):                                                                   # nœuds du bois
        cxn, cyn = X0 + dx * u, Y0 + dy * u
        e = (w0 + (w1 - w0) * u) * 0.8
        gfx.fill_poly(dst, np.array([(cxn + nx * e, cyn + ny * e), (cxn + dx / n * 3 + nx * e * 0.2, cyn + dy / n * 3 + ny * e * 0.2),
                                     (cxn - nx * e * 0.3, cyn - ny * e * 0.3)], np.float32), hexc('#4a321c'), 0.6 * al)
    gfx.line_mask_draw(dst, [seg], gold, width=max(1.0, 0.5 * k0), alpha=0.22 * al, blur=max(1.0, 0.8 * k0), additive=True)
    gfx.glow(dst, X0, Y0, 2.2 * k0, color=gold, gain=0.35 * al)                                 # lueur à la pointe
    r = np.random.default_rng(int(seed) * 977 + int(age))
    for i in range(7):                                                                      # paillettes d'or qui montent
        ph = (age * 0.035 + i / 7.0) % 1.0
        u = (i * 0.37 + 0.11) % 1.0
        sx = X0 + dx * u + math.sin(i * 2.1 + age * 0.2) * 1.2 * k0
        sy = Y0 + dy * u - ph * 3.5 * k0
        gfx.glow(dst, sx, sy, max(2.0, 0.35 * k0), color=hexc('#fff0b0'), gain=0.55 * al * math.sin(math.pi * ph))
    if T[1] < 0.5:                                                                          # grains de terre soulevés
        for _ in range(5):
            ox, oy = r.normal(0, 0.9 * k0), r.normal(-0.5 * k0, 0.6 * k0)
            s_ = max(1.2, r.uniform(0.12, 0.3) * k0)
            gfx.fill_poly(dst, np.array([(X0 + ox - s_, Y0 + oy), (X0 + ox, Y0 + oy - s_), (X0 + ox + s_, Y0 + oy), (X0 + ox, Y0 + oy + s_)],
                                        np.float32), hexc('#8a6a48'), 0.55 * al)


# ================================================================================================ la scène
def build(duree=110.0, final=False):
    D, S = kit.scene(duree, vue='r2:sommet', lumiere='dore')
    F = film2.Film(D, 14)
    M = F.acteur('Le Maître', x=-60.0, face=-1, pose='neutre')
    E = F.acteur('Evan', x=10.0, face=-1, pose='neutre_profil')
    TOUS = [M, E]
    st = dict(caches=[])
    lk = look2._look(D.bg)
    OMBRE = tuple(lk['ombre'][:2]) if lk and 'ombre' in lk else (0.5, 0.25)

    # ---------------------------------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible: a.visible = False; st['caches'].append(a)

    def gp(a, taille=0.82, tete=0.11, **kw):
        """gros plan cadré sur l'image AFFICHÉE (grand portrait d'Evan, Maître assis compris) ; l'autre sort du cadre"""
        tous(); seul(a)
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def gpE(pose, taille=0.95, **kw):
        E.face = -1; E.pose(pose)
        return gp(E, taille=taille, **kw)

    def champM(**kw):
        """le Maître parle, par-dessus l'épaule d'Evan (amorce)"""
        tous(); E.pose('neutre_profil')
        return kit.champ(D, M, E, **kw)

    def deux(hc=None, **kw):
        tous()
        return kit.plan_a_deux(D, M, E, hc=hc, **kw)

    def plongee(xc, dc, z, hc, duree=None, pousse=1.03, dy=0.0, label=None, garde=()):
        """plongée sur le sol : le point (xc, 0, dc) au centre de l'image (+ dy px), caméra à la hauteur hc ; seuls les
        persos de `garde` restent visibles (un perso hors du dessin ne doit pas dépasser du bord de l'insert)"""
        tous(); seul(*garde)
        cy = hc * (1.0 - DCAM / (DCAM + dc)) + dy / z
        return kit._coupe(D, 'insert', label, xc, cy, z, hc, duree, True, pousse)

    def marche(a, x1, vit=0.7, fps=5, fin=None):
        a.visible = True; a.face = 1 if x1 > a.x else -1
        a.play('marche', fps=fps, loop='loop')
        n = max(2, int(abs(x1 - a.x) / vit))

        def pas():
            for k in range(n // 13):
                son('combat/pas/pas_herbe_0%d' % (1 + k % 4), 0.12, at=a)
                yield 13
        tache(pas())
        yield from D.move(a, x=x1, dur=n, e='lin')
        if fin: a.pose(fin)

    def ambiance():
        while True:
            son('ambiance/vent/vent_parc_01', 0.34, dur=25.0, fi=2.0, fo=2.0)
            son('ambiance/vent/vent_fort_village_01', 0.09, dur=25.0, fi=3.0, fo=3.0)
            yield 22 * 30

    def rafale(vol=0.2):
        son('ambiance/vent/vent_fort_arbres_01', vol, dur=5.0, fi=1.2, fo=2.0)

    def trace(e, sons):
        """sons de la pointe qui racle la terre, calés sur l'horaire des cercles de l'effet e"""
        t0 = e['t0']
        for i, (cx, cv, R, a, b) in enumerate(e['p']['cercles']):
            if sons == 'grand':
                for j, u in enumerate((0.0, 0.34, 0.67)):
                    son('combat/chutes/glissade_terre_0%d' % (1 + 2 * j), 0.20, f=int(t0 + a + (b - a) * u), fo=0.1)
            else:
                son('combat/chutes/glissade_legere_0%d' % (1 + i % 2), 0.24, f=int(t0 + a), dur=min(0.6, (b - a) / 30.0 + 0.1), fo=0.12)

    def baton(e):
        cer = [(cx, cv, R, a + AVANCE, b + AVANCE) for (cx, cv, R, a, b) in e['p']['cercles']]
        son('combat/whoosh/whoosh_tissu_03', 0.12, f=e['t0'] - AVANCE)
        return D.fx('s14_baton', int(cer[-1][4]) + 40, 'over', delay=e['t0'] - D.f - AVANCE, cercles=cer, ombre=OMBRE)

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        tache(ambiance())
        D.mark('mus')
        # ======================================================== #0 : le sommet, les serveurs flottants ; ils arrivent
        kit._coupe(D, 'large', '#0 le sommet et les serveurs', -120.0, 210.0, 1.9, 58.0, 160, True, 1.06)
        tache(marche(E, -102.0, vit=0.7, fps=7))
        yield from marche(M, -172.0, vit=0.7, fps=5)
        D.mark('arrivee')
        # plan moyen : ils finissent leur marche au bord de la vue
        tous()
        kit._coupe(D, 'large', '#0 ils arrivent', -186.0, (0.84 - 0.5) * H / 6.2, 6.2, 30.0, 110, True, 1.03)
        D.cam.to(110, 'io', cx=-178.0)
        tache(marche(E, XE, vit=0.6, fps=7, fin='neutre_profil'))
        yield from marche(M, XM, vit=0.7, fps=5, fin='neutre')
        yield 12
        # ======================================================== #1 : de dos face à la vue ; le vent souffle doucement
        M.pose('de_dos'); E.pose('de_dos')
        kit.plan_large(D, -176.0, z=4.2, pieds=0.9, hc=30.0, duree=150, pousse=1.045, label='#1 le vent')
        rafale(0.22)
        D.mark('vent')
        yield 118
        # #2 : le Maître se retourne vers Evan
        M.face = 1
        M.play('se_retourne_depuis_le_dos', fps=6, loop='once')
        yield 30
        M.pose('neutre')
        # ======================================================== #2–7 : questions / réponses
        champM(duree=140, label='#2 le Maître')
        yield 6
        yield from F.L(2, geste='parle_main_levee', fps=4, apres='neutre')
        gpE('portrait_poing_determine', duree=110, label='#3 Evan')
        yield 4
        yield from F.L(3)
        M.pose('neutre')
        gp(M, taille=0.8, duree=80, label='#4 Pourquoi ?')
        yield 8
        yield from F.L(4)
        gpE('portrait_main_poitrine', duree=120, label='#5 Evan')
        yield 4
        yield from F.L(5)
        champM(duree=150, label='#6 le Maître')
        yield 4
        yield from F.L(6, geste='parle_main_levee', fps=4, apres='neutre')
        # #7 (longue) : Evan baisse la tête ; contrechamp du Maître qui écoute ; retour sur Evan
        E.face = -1; E.pose('neutre_profil')
        gp(E, taille=0.78, duree=240, pousse=1.05, label='#7 Evan')
        yield 4
        n7 = F.duree(7)
        tache(F.L(7, geste='tete_baissee_triste', fps=5, apres='tete_baissee'))
        yield int(n7 * 0.45)
        M.pose('neutre')
        gp(M, taille=0.78, duree=90, label='#7 le Maître écoute')
        yield 76
        M.play('cligne_des_yeux', fps=8, loop='once')
        yield 18
        M.pose('neutre')
        E.pose('abattu')
        gp(E, taille=0.7, duree=200, pousse=1.03, label='#7 Evan (fin)')
        yield max(10, n7 - int(n7 * 0.45) - 94)
        yield 20
        # ======================================================== #8 : le Maître s'assoit sur une pierre
        E.pose('neutre_profil')
        tous()
        kit._coupe(D, 'large', '#8 vers la pierre', -232.0, (0.84 - 0.5) * H / 5.6, 5.6, 30.0, 110, True, 1.02)
        yield 10
        yield from marche(M, -258.0, vit=0.55, fps=5)
        M.pose('neutre')
        # coupe : il est monté sur la pierre, il s'assoit
        M.warp(AX, AY); M.d = AD; M.face = 1; M.pose('neutre')
        tous(); seul(M)
        kit._coupe(D, 'large', '#8 il s\'assoit', -292.0, AY + 22.0, 13.0, 24.0, 90, True, 1.03)
        yield 8
        M.play('s_agenouille', fps=4, loop='once')
        son('combat/whoosh/whoosh_vetement_01', 0.16)
        yield 26
        M.pose('genou_a_terre')
        son('combat/chutes/glissade_legere_02', 0.10)
        yield 30
        D.mark('assis')
        # ======================================================== #9–15 : le serveur sans membres
        champM(duree=120, label='#9 le Maître (assis)')
        yield 8
        yield from F.L(9)
        gpE('portrait_explique', duree=100, label='#10 Evan')
        yield 4
        yield from F.L(10)
        gp(M, taille=0.8, duree=130, label='#11 le Maître')
        yield 6
        yield from F.L(11)
        gpE('portrait_serieux', duree=70, label='#12 Ouais.')
        yield 4
        yield from F.L(12)
        champM(duree=110, pousse=1.06, label='#13 le Maître')
        yield 6
        yield from F.L(13)
        gpE('portrait_yeux_fermes', duree=100, label='#14 Evan')
        yield 4
        yield from F.L(14)
        gp(M, taille=0.9, duree=110, pousse=1.05, label='#15 Techniquement.')
        yield 10
        yield from F.L(15, pause=10)
        # il appelle le bâton par psychokinésie (aura or pâle)
        D.fx('r_aura', 54, 'under', attach=M, h=36, l=14, couleur='or', intensite=[(0, 0.0), (12, 0.32)], etincelles=3)
        D.fx('r_aura', 54, 'over', attach=M, h=36, l=14, couleur='or', devant=1.0, intensite=[(0, 0.0), (12, 0.14)], etincelles=0)
        son('combat/whoosh/whoosh_tissu_01', 0.14)
        yield 48
        M.pose('accroupi_regarde_en_bas')
        D.mark('dessin0')
        # ======================================================== #16 : insert au sol, le grand cercle
        dxc, dvc = SM.DESSIN[0], SM.DESSIN[1]
        plongee(dxc, dvc, 15.5, 115.0, duree=150, pousse=1.04, dy=10.0, label='#16 le grand cercle')
        e1 = SM.dessine(D, 'grand', debut=16, duree=54)
        e1['keep'] = True
        baton(e1); trace(e1, 'grand')
        yield 16 + 54 + 18
        # ======================================================== #17 : « Un rôle peut te donner une autorité… »
        n17 = F.duree(17)
        tache(F.L(17, pose='accroupi_regarde_en_bas'))
        yield 50
        gp(M, taille=0.82, duree=130, pousse=1.04, label='#17 le Maître')
        yield 120
        gpE('portrait_serieux', duree=90, label='#17 Evan écoute')
        yield 80
        E.pose('neutre_profil')
        deux(hc=78.0, duree=max(60, n17 - 250 + 10), pousse=1.03, label='#17 le dessin entre eux')
        yield max(30, n17 - 250)
        # ======================================================== #18 : insert au sol, les petits cercles
        plongee(dxc - 2.0, dvc - 4.0, 12.5, 120.0, duree=150, pousse=1.04, dy=0.0, label='#18 les petits cercles')
        yield 6
        e2 = SM.dessine(D, 'petits', debut=16, duree_petit=12, pause=6)
        e2['keep'] = True
        baton(e2); trace(e2, 'petits')
        yield 16 + 6 * 18 + 14
        # ======================================================== #19 : « Un fondateur sans membres… »
        plongee(-244.0, -10.0, 8.4, 78.0, duree=200, pousse=1.05, dy=-60.0, label='#19 le Maître et son dessin', garde=(M,))
        yield 6
        yield from F.L(19, pose='accroupi_regarde_en_bas', apres='genou_a_terre')
        # ======================================================== #20–27
        gpE('portrait_explique', duree=110, label='#20 Evan')
        yield 4
        yield from F.L(20)
        champM(duree=120, label='#21 le Maître')
        yield 6
        yield from F.L(21)
        # #22 : Evan réfléchit (silence)
        E.face = -1; E.play('reflexion_main_menton', fps=3, loop='once')
        gp(E, taille=0.76, duree=80, label='#22 Evan réfléchit')
        D.mark('reflechit')
        yield 70
        E.pose('reflexion')
        gp(M, taille=0.86, duree=200, pousse=1.05, label='#23 le Maître')
        yield 8
        yield from F.L(23)
        gpE('portrait_poing_serre', duree=150, label='#24 Evan')
        yield 4
        yield from F.L(24)
        champM(duree=150, pousse=1.05, label='#25 le Maître')
        yield 6
        yield from F.L(25)
        # #26 : aucune réponse (silence, le vent)
        E.face = -1; E.pose('neutre_profil')
        gp(E, taille=0.76, duree=100, pousse=1.04, label='#26 aucune réponse')
        yield 10
        E.play('tete_baissee_triste', fps=4, loop='once')
        D.mark('silence')
        rafale(0.16)
        yield 70
        E.pose('tete_baissee')
        # #27 (longue) : plan à deux avec le dessin, puis gros plan du Maître
        n27 = F.duree(27)
        deux(hc=74.0, duree=130, pousse=1.03, label='#27 plan à deux')
        yield 6
        tache(F.L(27))
        yield 120
        gp(M, taille=0.84, duree=max(60, n27 - 110), pousse=1.06, label='#27 le Maître')
        yield max(20, n27 - 120)
        # ======================================================== #28 : le Maître se relève (sur la pierre)
        E.pose('neutre_profil')
        tous(); seul(M)
        kit._coupe(D, 'large', '#28 il se relève', -292.0, AY + 22.0, 12.0, 22.0, 100, True, 1.02)
        yield 10
        M.play('se_releve', fps=4, loop='once')
        son('combat/whoosh/whoosh_tissu_02', 0.16)
        yield 28
        M.pose('neutre')
        yield 22
        # ======================================================== #29 : contre-plongée sur le Maître debout sur la pierre
        tous(); seul(M)
        z29 = 0.86 * H / kit.hauteur_debout(M)
        kit._coupe(D, 'gros', '#29 le Maître debout', AX + 0.14 * W / z29, AY + 32.0 - 0.36 * H / z29, z29, AY + 8.0, 260, True, 1.05)
        D.kit['cadre'] = M; D.kit['sx_parle'] = 0.36
        yield 8
        yield from F.L(29, geste='parle_main_levee', fps=4, apres='neutre')
        # réaction d'Evan, puis la caméra s'éloigne du sommet
        gpE('portrait_poing_2', duree=70, label='Evan acquiesce')
        D.mark('final')
        yield 64
        E.face = -1; E.pose('neutre_profil')
        tous()
        kit._coupe(D, 'large', 'fin : le sommet', -200.0, 150.0, 2.4, 52.0, 170, False, 1.0)
        D.cam.to(170, 'io', cx=-150.0, cy=230.0, z=1.6, hc_base=70.0)
        yield 160
        D.mark('fin')
        F.fin()
        yield D.N

    D.run(main())
    m = D.marks
    cles = [(0, -6.0), (m.get('vent', 200) + 100, -7.0), (m.get('vent', 200) + 160, -13.0)]
    if 'dessin0' in m: cles += [(m['dessin0'] - 6, -13.0), (m['dessin0'] + 20, -10.0), (m['dessin0'] + 66, -13.0)]
    if 'reflechit' in m: cles += [(m['reflechit'], -13.0), (m['reflechit'] + 20, -10.5), (m['reflechit'] + 62, -13.0)]
    if 'silence' in m: cles += [(m['silence'], -13.0), (m['silence'] + 20, -10.0), (m['silence'] + 70, -13.0)]
    if 'final' in m: cles += [(m['final'] - 4, -13.0), (m['final'] + 50, -6.0)]
    kit.musique(D, MP3, debut_s=0.0, db=0.0, fondu_in=2.5, fondu_out=2.5, cles=sorted(cles))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0, final=True)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(18, 30))
