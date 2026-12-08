"""s10 « Bienvenue chez les fondateurs » (film 2, acte III) — battements #0 à #26. Scène de DIALOGUE (comédie, puis solennel).

Le temple-académie (décor `temple`, lumière `jour`) sur sa montagne ; des dizaines de fondateurs (planches `fond3`…`fond6`)
dans la cour.
  #0–2   plan d'ensemble du temple, Evan arrive dans la cour, lève les yeux ; la porte et ses symboles de rôles gravés (#1) ;
         « Google Meet » (#2, gros plan portrait).
  #3–13  la file d'inscription : l'organisateur est HORS CHAMP (à droite, voix + sous-titres seulement) ; son formulaire
         (interface « s10_form » dessinée ici) se remplit à l'écran : Nom / Serveur / Nombre de membres (« 100 » -> « 100 000 »
         -> effacé -> « 10 000 » -> « 100 »).
  #14–17 Fondateur 1 (fond1) et Fondateur 2 (fond2), derrière lui dans la file, se moquent ; « Vous voulez un cookie ? »,
         silence gêné.
  #18    inscription validée (clochette de comptoir) ; la tenue pliée (effet « s10_tenue ») glisse depuis le hors-champ dans sa
         main ; coupe : il porte le BANDEAU rouge d'entraînement (peint au pixel sur ses images : peau « s10_bandeau »).
  #19–26 la foule rassemblée face à la porte (de dos) ; cloche de bronze ; le Maître apparaît en haut des marches et avance
         lentement ; le murmure s'éteint, la musique aussi ; gros plans du Maître (ramené au premier plan pour le cadrage) et
         contrechamps de la foule (de face, devant les dortoirs) ; #24 aparté d'Evan (petite police, voix basse) ; #25 le
         Maître le désigne ; toute la foule se tourne vers lui ; « Putain. »
Musique : 09_epilogue_joyeux/careless_summer.mp3 (bas sous les répliques ; éteinte à l'apparition du Maître ; revient sur la fin).

  python3 -I scenes2/s10_chez_les_fondateurs.py build | png [images…] | (rien) -> out/film2/s10.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, ui, gfx, sprites
from engine.fx import fx
from engine.gfx import W, H, hexc

NOM = 's10'
MP3 = 'assets/music/libres/09_epilogue_joyeux/careless_summer.mp3'
XE = -430.0                    # place d'Evan devant le bureau d'inscription (l'organisateur est hors champ, à droite)
XR = -1040.0                   # contrechamps (vus depuis les marches) : devant les dortoirs, pas devant la porte
DM, YM = 592.0, 30.0           # le Maître sur la plus haute marche (marches : carte d = 585, 5 marches, dessus y = 30)


# ================================================================================================ bandeau d'entraînement
# rangées (y, x0, x1) en pixels de la BOÎTE de la planche evan2 (peintes seulement sur le perso) + pans du nœud (toujours)
R1, R2, RO = (232, 52, 46), (158, 24, 30), (52, 12, 16)
BANDEAU = {
    'r1_0': dict(rangs=[(4, 6, 17, R1), (5, 6, 17, R2)], bouts=[(5, 4, RO), (5, 5, RO), (18, 4, RO), (18, 5, RO)],
                 pans=[(4, 6, R1), (3, 6, R2), (3, 7, R1), (2, 7, R2), (2, 8, R1), (1, 8, R2)]),
    'r1_17': dict(rangs=[(4, 3, 17, R1), (5, 3, 17, R2)], bouts=[(18, 4, RO), (18, 5, RO)],
                  pans=[(2, 4, R1), (2, 5, R2), (1, 6, R1), (1, 7, R2), (0, 7, R1), (0, 8, R2)]),
    'r10_1': dict(rangs=[(4, 3, 17, R1), (5, 3, 17, R2)], bouts=[(18, 4, RO), (18, 5, RO)],
                  pans=[(2, 4, R1), (2, 5, R2), (1, 6, R1), (1, 7, R2), (0, 7, R1), (0, 8, R2)]),
    'r79_33': dict(rangs=[(6, 2, 16, R1), (7, 2, 16, R2)], bouts=[],
                   pans=[(9, 8, R2), (10, 8, R2), (8, 9, R1), (8, 10, R2), (8, 11, R1), (11, 9, R1), (11, 10, R2), (12, 11, R1)]),
}
PEAU = 's10_bandeau'


def prepare_bandeau(sh):
    """images d'Evan AVEC le bandeau, mises dans le cache de la planche sous la peau PEAU (render.draw_actor et look2 passent
    par sheet.frame_skin : une image absente du cache serait « recolorée » à l'identique, donc sans bandeau)"""
    sprites.SKINS.setdefault(PEAU, {})
    for gk, sp in BANDEAU.items():
        for faces in ('R', 'L'):
            b = sh.frame(gk, faces, False)
            im = b.rgba.copy()
            h, w = im.shape[:2]

            def px(bx, by):
                x, y = bx - b.tx, by - b.ty
                if b.flip: x = b.w - 1 - x
                return (x, y) if 0 <= x < w and 0 <= y < h else None
            for (y, x0, x1, c) in sp['rangs']:
                for bx in range(x0, x1 + 1):
                    q = px(bx, y)
                    if q and im[q[1], q[0], 3] > 0: im[q[1], q[0], :3] = c
            for (bx, by, c) in sp['bouts'] + sp['pans']:
                q = px(bx, by)
                if q: im[q[1], q[0], :3] = c; im[q[1], q[0], 3] = 255
            sh.frames[(gk, faces, False, PEAU)] = sprites.Frame(np.ascontiguousarray(im), b.ax, b.ay, b.cx, b.cy, b.key, b.tx, b.ty,
                                                                b.bw, b.flip)


# ================================================================================================ tenue pliée (effet)
@fx('s10_tenue')
def _tenue(dst, cam, age, dur, seed, p):
    """tenue d'entraînement pliée : kimono blanc plié, ceinture noire, bandeau rouge roulé dessus. p : x, y (bas), a"""
    al = float(p.get('a', 1.0))
    if al <= 0.02: return
    x, y = float(p['x']), float(p.get('y', 0.0))
    w, h = 10.0, 4.6
    X0, Y1 = cam.w2s(x - w / 2, y)
    X1, Y0 = cam.w2s(x + w / 2, y + h)
    z = cam.z
    ol = max(1.0, 0.8 * z)
    ui.fill_poly(dst, ui.rrect(X0 - ol, Y0 - ol, X1 + ol, Y1 + ol, 0.8 * z), (14, 12, 12), al)
    ui.fill_poly(dst, ui.rrect(X0, Y0, X1, Y1, 0.6 * z), hexc('#ecebe4'), al)
    ui.fill_poly(dst, ui.rrect(X0, Y0 + (Y1 - Y0) * 0.5, X1, Y1, 0.6 * z), hexc('#c9c6bc'), al)           # pli
    gfx.line_mask_draw(dst, [np.array([(X0 + 0.5 * z, Y0 + (Y1 - Y0) * 0.5), (X1 - 0.5 * z, Y0 + (Y1 - Y0) * 0.5)], np.float32)],
                       (150, 150, 145), width=max(1.0, 0.3 * z), alpha=al, blur=0.0, additive=False)
    bx0, bx1 = X0 + (X1 - X0) * 0.58, X0 + (X1 - X0) * 0.74                                                  # ceinture noire
    ui.fill_poly(dst, np.array([(bx0, Y0), (bx1, Y0), (bx1, Y1), (bx0, Y1)], np.float32), hexc('#1c1a1c'), al)
    rx0, rx1 = X0 + (X1 - X0) * 0.12, X0 + (X1 - X0) * 0.46                                                  # bandeau roulé
    ry = Y0 - 0.9 * z
    ui.fill_poly(dst, ui.rrect(rx0 - ol, ry - ol, rx1 + ol, Y0 + 0.6 * z + ol, 0.9 * z), (14, 12, 12), al)
    ui.fill_poly(dst, ui.rrect(rx0, ry, rx1, Y0 + 0.6 * z, 0.8 * z), hexc('#d8332e'), al)
    ui.fill_poly(dst, ui.rrect(rx0, ry, rx1, ry + 0.6 * z, 0.4 * z), hexc('#f0645a'), al * 0.9)


# ================================================================================================ formulaire (interface)
def _saisie(evs, f, cps=2.0, efface=1.4):
    """texte affiché d'un champ à l'image f : chaque événement (image, texte) remplace le précédent en effaçant puis en tapant"""
    prev, cur, t0 = '', '', None
    for (fe, txt) in evs:
        if fe > f: break
        prev, cur, t0 = (cur if t0 is None else _fige(prev, cur, fe - t0, cps, efface)), txt, fe
    if t0 is None: return '', False
    return _fige(prev, cur, f - t0, cps, efface), True


def _fige(a, b, age, cps, efface):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]: k += 1
    nd = len(a) - k
    td = nd * efface
    if age < td: return a[:len(a) - int(age / efface)]
    return b[:k + int((age - td) / cps)]


def form_ui(dst, f, p):
    t = p.get('t', 0); dur = p.get('dur') or 10 ** 9
    k = min(ui.ease(min(1.0, (t + 1) / 8.0), 'out3'), ui.ease(min(1.0, max(0.0, (dur - t) / 8.0)), 'out'))
    if k <= 0.01: return
    fa = p['f0'] + t                                       # image absolue
    vis = True
    for (fe, v) in p.get('vis', ()):
        if fe <= fa: vis = v
    if not vis: return                                     # caché dans les plans où il masquerait un perso
    x1 = W - 64; w = 720; x0 = x1 - w; y0 = 64 - (1 - k) * 30
    lh = 92; h = 96 + 3 * lh + 34
    ui.fill_poly(dst, ui.rrect(x0 + 8, y0 + 10, x1 + 8, y0 + h + 10, 22), (0, 0, 0), 0.38 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y0 + h, 22), hexc(ui.KIT['card']), 0.96 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y0 + 72, 22), hexc('#5865f2'), k)
    ui.fill_poly(dst, np.array([(x0, y0 + 50), (x1, y0 + 50), (x1, y0 + 72), (x0, y0 + 72)], np.float32), hexc('#5865f2'), k)
    ui.put_text(dst, 'INSCRIPTION', x0 + 30, y0 + 14, 'montbold', 40, '#ffffff', alpha=k, spacing=2)
    sous = 'Académie des fondateurs'
    ui.put_text(dst, sous, x1 - 30 - ui.text_w(sous, 'monts', 28), y0 + 22, 'monts', 28, '#dfe3ff', alpha=k)
    act = -1
    for (fe, i) in p['actif']:
        if fe <= fa: act = i
    for i, (lab, evs) in enumerate(p['champs']):
        yy = y0 + 96 + i * lh
        ui.put_text(dst, lab, x0 + 30, yy, 'montbold', 28, ui.KIT['muted'], alpha=k, spacing=1)
        bx0, by0, bx1, by1 = x0 + 28, yy + 36, x1 - 28, yy + 36 + 46
        ui.fill_poly(dst, ui.rrect(bx0, by0, bx1, by1, 8), hexc(ui.KIT['card2']), k)
        if i == act: ui.fill_poly(dst, ui.rrect(bx0, by1 - 4, bx1, by1, 2), hexc('#5865f2'), k)
        txt, _ = _saisie(evs, fa)
        ui.put_text(dst, txt, bx0 + 16, by0 + 5, 'monts', 32, ui.KIT['text'], alpha=k)
        if i == act and (fa // 15) % 2 == 0:
            cx = bx0 + 18 + (ui.text_w(txt, 'monts', 32) if txt else 0)
            ui.fill_poly(dst, np.array([(cx, by0 + 9), (cx + 3, by0 + 9), (cx + 3, by1 - 9), (cx, by1 - 9)], np.float32),
                         hexc('#ffffff'), k)
    v = p.get('valide')
    if v is not None and fa >= v:                          # tampon « inscription validée »
        kv = ui.ease(min(1.0, (fa - v + 1) / 6.0), 'out3')
        s = 1.4 - 0.4 * kv
        tw = ui.text_w('INSCRIPTION VALIDÉE', 'montbold', int(46 * s))
        cx, cy = (x0 + x1) / 2, y0 + h / 2 + 20
        ui.fill_poly(dst, ui.rrect(cx - tw / 2 - 26, cy - 40 * s, cx + tw / 2 + 26, cy + 40 * s, 14), hexc('#23a55a'), 0.94 * k * kv)
        ui.put_text(dst, 'INSCRIPTION VALIDÉE', cx, cy - 30 * s, 'montbold', int(46 * s), '#ffffff', anchor='c', alpha=k * kv)


ui.UI['s10_form'] = form_ui


# ================================================================================================ la scène
FOULE = [   # (planche, x, d, pose, face) dans la cour avant l'arrivée du Maître : des groupes qui discutent
    ('fond3', -1150, 210, 'parle_trois_quarts', 1), ('fond5', -1105, 225, 'neutre_3_4_calme', -1),
    ('fond4', -880, 330, 'neutre_profil', 1), ('fond6', -835, 345, 'parle_trois_quarts', -1),
    ('fond5', -690, 160, 'main_au_menton_3_4', 1),
    ('fond6', -300, 250, 'de_dos_debout', 1), ('fond3', -250, 262, 'de_dos_regarde_le_fond', 1),
    ('fond4', -60, 420, 'sur_de_lui_yeux_mi_clos', 1), ('fond3', -15, 432, 'hm_bouche_ouverte', -1),
    ('fond5', 230, 300, 'explique_bras_ouverts', 1), ('fond6', 280, 310, 'neutre_profil', -1),
    ('fond4', 520, 190, 'geste_cool', -1), ('fond3', 600, 380, 'main_en_visiere', 1),
    ('fond6', 860, 250, 'yeux_fermes_calme', -1), ('fond5', 940, 455, 'serieux_3_4', 1),
]
DOS = {'fond1': 'de_dos', 'fond2': 'de_dos', 'fond3': 'de_dos_debout', 'fond4': 'de_dos', 'fond5': 'de_dos', 'fond6': 'de_dos_debout'}
FACE = {'fond1': 'neutre_de_face', 'fond2': 'de_face_determine', 'fond3': 'de_face_neutre', 'fond4': 'neutre_de_face_2',
        'fond5': 'de_face_determine', 'fond6': 'de_face_neutre'}
# la foule rassemblée face à la porte (#19…) : rangées derrière Evan (x, d) ; les extras dans l'ordre de FOULE
RANGS = [(-150, 166), (90, 162), (-190, 208), (-112, 214), (-28, 206), (50, 212), (130, 204), (-160, 262), (-70, 268),
         (20, 258), (110, 266), (185, 272), (-100, 322), (0, 330), (95, 318)]


def build(duree=95.0, final=False):
    D, S = kit.scene(duree, vue='r2:temple', lumiere='jour')
    F = film2.Film(D, 10)
    E = F.acteur('Evan', x=-640.0, face=1, pose='neutre_profil')
    F1 = F.acteur('Fondateur 1', x=XE - 50, face=1, pose='neutre_profil')
    F2 = F.acteur('Fondateur 2', x=XE - 90, face=1, d=4.0, pose='neutre_3_4_calme')
    M = F.acteur('Le Maître', x=-120.0, face=1, d=DM, pose='neutre')
    M.y = YM; M.visible = False
    Q = [kit.acteur(D, 'fond6', XE - 132, 1, 6.0, 'neutre_profil'), kit.acteur(D, 'fond4', XE - 170, 1, 2.0, 'neutre_profil')]
    X = [kit.acteur(D, c, x, f, d, p) for (c, x, d, p, f) in FOULE]
    prepare_bandeau(E.sh)
    TOUS = [E, F1, F2, M] + Q + X
    st = dict(caches=[], murmure=[], parle=True)

    # ---------------------------------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    def plus_tard(n, fn):
        def g():
            yield n
            fn()
        return tache(g())

    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible: a.visible = False; st['caches'].append(a)

    def gp(a, taille=0.82, tete=0.11, garde=(), **kw):
        """gros plan cadré sur l'image AFFICHÉE (grand portrait d'Evan compris) ; les autres sortent du cadre"""
        tous(); seul(a, *garde)
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def groupe(*acts, cache=(), **kw):
        tous(); seul(*[b for b in TOUS if b not in cache])
        return kit.plan_groupe(D, *acts, **kw)

    def deux(a, b, **kw):
        tous()
        return kit.plan_a_deux(D, a, b, **kw)

    def large(cx, z, cache=(), **kw):
        tous(); seul(*[b for b in TOUS if b not in cache])
        return kit.plan_large(D, cx, z=z, **kw)

    def cadre_loin(xc, yc, d, s, hc=40.0, duree=None, pousse=1.03, label=None):
        """cadre un objet à la profondeur d (porte, marches) : zoom s à cette profondeur, centre (xc, yc) au milieu de l'image"""
        tous()
        z = s * (300.0 + d) / 300.0
        cy = hc + (yc - hc) * s / z
        return kit._coupe(D, 'large', label, xc, cy, z, hc, duree, True, pousse)

    def marche(a, x1, vit=1.3, fps=None, anim='marche', fin=None, pas=True):
        a.visible = True; a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        n = max(2, int(abs(x1 - a.x) / vit))
        if pas:
            def g():
                for k in range(n // 11):
                    son('combat/pas/pas_baskets_0%d' % (1 + k % 4), 0.16, at=a)
                    yield 11
            tache(g())
        yield from D.move(a, x=x1, dur=n, e='lin')
        if fin: a.pose(fin)

    def ambiance():
        while True:
            son('ambiance/vent/vent_foret_01', 0.30, dur=25.0, fi=2.0, fo=2.0)
            son('ambiance/matin/parc_oiseaux_01', 0.16, dur=24.0, fi=2.0, fo=2.0)
            yield 22 * 30

    def murmure():
        while st['parle']:
            st['murmure'].append(son('ambiance/foule/murmure_foule_exterieur_01', 0.20, dur=25.0, fi=1.5, fo=1.5))
            for _ in range(22 * 30):
                if not st['parle']: return
                yield 1

    def silence_foule(fo=1.6):
        """#20 : la foule se tait (le murmure en cours s'éteint)"""
        st['parle'] = False
        for e in st['murmure']:
            if e['f'] <= D.f < e['f'] + e.get('dur', 25.0) * 30:
                e['dur'] = (D.f - e['f']) / 30.0 + fo; e['fo'] = fo

    # formulaire : événements (image, texte) par champ, champ actif
    champs = [('Nom', []), ('Serveur', []), ('Nombre de membres', [])]
    form = dict(champs=champs, actif=[], valide=None, vis=[])

    def voit(v): form['vis'].append((D.f, v))

    def tape(i, txt, delai=0, son_=True):
        f = D.f + delai
        champs[i][1].append((f, txt))
        if son_ and txt: son('tech/clavier/clavier_lent_0%d' % (1 + i % 3), 0.32, f=f, dur=min(1.6, 0.07 * len(txt) + 0.4), fo=0.2)

    def actif(i, delai=0): form['actif'].append((D.f + delai, i))

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        tache(ambiance()); tache(murmure())
        D.mark('mus')
        for a in [F1, F2] + Q: a.visible = False
        # ======================================================== #0 : le temple sur la montagne, la foule
        large(0.0, 1.9, duree=150, pousse=1.07, pieds=0.86, hc=40.0, label='#0 le temple sur la montagne')
        yield 118
        # Evan entre dans la cour (travelling)
        large(-560.0, 4.6, duree=180, pousse=1.04, pieds=0.84, hc=36.0, label='#0 Evan arrive')
        D.cam.to(180, 'io', cx=-450.0)
        yield from marche(E, XE + 60, vit=1.45)
        E.pose('regarde_en_l_air')
        yield 34
        # ======================================================== #1 : la porte, les symboles des rôles gravés
        son('ambiance/vent/vent_foret_01', 0.10, dur=4.0, fi=0.5, fo=1.0)
        cadre_loin(-150.0, 175.0, 610.0, 3.3, duree=110, pousse=1.0, label='#1 symboles gravés')
        D.cam.to(110, 'io', cx=150.0)
        yield 112
        # ======================================================== #2 : « Google Meet »
        E.face = 1
        E.pose('portrait_main_poitrine')
        gp(E, taille=0.95, duree=110, label='#2 Evan')
        yield 6
        yield from F.L(2)
        E.pose('neutre_profil'); E.warp(XE)
        for a in [F1, F2] + Q: a.visible = True
        # ======================================================== #3 : la file d'inscription, le formulaire
        groupe(Q[1], Q[0], F2, F1, E, duree=130, pousse=1.03, label='#3 la file d\'inscription')
        yield 26
        D.ui('s10_form', None, f0=D.f, **form)
        st['form'] = D.uis[-1]
        son('tech/notifications/pop_instrument_01', 0.35)
        actif(0, 8)
        yield 60
        # ======================================================== #4–7 : nom, serveur
        gp(E, taille=0.62, tete=0.2, duree=260, pousse=1.04, label='#4 Evan au bureau')
        yield 6
        yield from F.L(4, pos='bas')
        yield from F.L(5, pos='bas')
        tape(0, 'Evan', 2); actif(1, 14)
        yield 16
        yield from F.L(6, pos='bas')
        yield from F.L(7, pose='pouce_leve', pos='bas')
        tape(1, 'FPE', 2); actif(2, 12)
        yield 14
        # ======================================================== #8–13 : nombre de membres
        groupe(F2, F1, E, duree=120, pousse=1.03, label='#8 nombre de membres')
        voit(False)
        yield 4
        yield from F.L(8, pos='bas')
        gp(E, taille=0.78, duree=90, label='#9 Euh... Cent.')
        voit(True)
        yield 4
        yield from F.L(9, pose='gene', pos='bas')
        tape(2, '100', 2)
        yield 12
        F1.pose('sur_de_lui_yeux_mi_clos'); F2.pose('blase_yeux_mi_clos')
        deux(F2, F1, duree=90, pousse=1.03, label='#10 cent mille ?')
        voit(False)
        yield 2
        tape(2, '100 000', 18)
        yield from F.L(10, pos='bas')
        gp(E, taille=0.78, duree=70, label='#11 Non.')
        voit(True)
        yield 3
        yield from F.L(11, pose='nerveux', pos='bas')
        tape(2, '', 0, son_=False); son('tech/clavier/clavier_bureau_01', 0.28, dur=0.6, fo=0.15)
        yield 10
        groupe(F2, F1, E, duree=90, pousse=1.03, label='#12 dix mille ?')
        voit(False)
        yield 2
        tape(2, '10 000', 16)
        yield from F.L(12, pos='bas')
        E.pose('portrait_explique')
        gp(E, taille=0.95, duree=90, label='#13 Non, non. Cent.')
        voit(True)
        yield 3
        yield from F.L(13, pos='bas')
        E.pose('neutre_profil')
        tape(2, '100', 0)
        # ======================================================== #14–16 : les deux fondateurs rigolent
        F1.pose('pointe_du_doigt'); F2.pose('tete_renversee')
        deux(F2, F1, duree=110, pousse=1.04, label='#14 ils rigolent')
        voit(False)
        son('ambiance/foule/murmure_foule_exterieur_02', 0.08, dur=2.0, fi=0.2, fo=0.8)
        yield 42
        F1.pose('pointe_du_doigt')
        gp(F1, taille=0.8, duree=110, label='#15 Fondateur 1')
        yield 4
        yield from F.L(15, pos='bas')
        F1.pose('neutre_profil')
        gp(F2, taille=0.8, duree=200, label='#16 Fondateur 2')
        yield 4
        yield from F.L(16, pose='explique_bras_ouverts', apres='neutre_3_4_calme', pos='bas')
        # ======================================================== #17 : « Vous voulez un cookie ? »
        E.face = -1; E.pose('portrait_bras_croises')
        gp(E, taille=0.95, duree=100, label='#17 un cookie ?')
        yield 8
        yield from F.L(17)
        E.pose('neutre_profil'); E.face = -1
        # silence gêné
        F1.pose('choque'); F2.pose('main_a_la_joue_dubitatif'); F1.face = 1; F2.face = 1
        deux(F2, F1, duree=50, pousse=1.02, label='silence gêné')
        D.mark('gene0')
        yield 42
        D.mark('gene1')
        # ======================================================== #18 : la tenue d'entraînement
        F1.pose('neutre_profil'); F2.pose('neutre_3_4_calme')
        E.face = -1; E.pose('r70_5')                       # (image tournée vers la gauche sur la planche : face -1 = main vers le bureau)
        gp(E, taille=0.6, tete=0.22, duree=110, pousse=1.03, cote=0.33, label='#18 la tenue')
        voit(True)
        form['valide'] = D.f + 4
        son('tech/notifications/clochette_comptoir_01', 0.5, f=D.f + 4)
        bx0, bx1, by0, by1 = kit.bbox(E)
        hx, hy = bx1 - 2.5, E.y + 13.8
        t = D.fx('s10_tenue', 80, 'over', x=hx + 60.0, y=hy, a=1.0)
        t['keep'] = True

        def glisse():
            for k in range(31):
                u = max(0.0, min(1.0, (k - 14) / 16.0))
                D.fx_set(t, x=hx + 60.0 - 59.0 * (1 - (1 - u) ** 3))
                yield 1
        tache(glisse())
        plus_tard(14, lambda: son('combat/whoosh/whoosh_vetement_02', 0.35))
        st['form']['dur'] = D.f - st['form']['t0'] + 48
        yield 70
        D.stop_fx(t, 0)
        # coupe : il a noué le bandeau
        E.skin = PEAU; E.face = 1; E.pose('neutre_face')
        son('combat/whoosh/whoosh_tissu_02', 0.3)
        gp(E, taille=0.72, duree=60, label='#18 le bandeau')
        yield 52
        # ======================================================== #19–20 : le Maître en haut des marches ; silence
        for a, (x, d) in zip(X, RANGS):
            a.warp(x); a.d = float(d); a.face = 1; a.pose(DOS[a.char])
        for a in Q: a.visible = False
        E.warp(-35.0); E.d = 150.0; E.face = 1; E.pose('de_dos')
        F1.warp(-92.0); F1.d = 156.0; F1.face = 1; F1.pose('de_dos')
        F2.warp(22.0); F2.d = 152.0; F2.face = 1; F2.pose('de_dos')
        M.visible = True; M.face = 1; M.d = 0.0; M.shadow = False
        HC, SM = 95.0, 4.0
        cadre_loin(0.0, 90.0, DM, SM, hc=HC, duree=200, pousse=1.12, label='#19 le Maître en haut des marches')
        M.noblur = True
        k = 300.0 / (300.0 + DM)                           # vu à la profondeur DM, mais posé au premier plan (net) à l'échelle k

        def sur_marches(xt):
            cx = D.cam.cx
            M.x = M.px = cx + (xt - cx) * k; M.y = M.py = HC - (HC - YM) * k; M.sx = M.sy = k
        sur_marches(-100.0)
        for a in Q: a.visible = False
        D.mark('maitre')
        son('tech/notifications/cloche_bronze_01', 0.55)
        yield 12
        M.play('marche', fps=5, loop='loop')
        xt = -100.0
        for _ in range(118):
            xt += 0.85; sur_marches(xt)
            yield 1
        M.pose('face_camera')
        silence_foule()
        D.mark('silence')
        yield 40
        M.sx = M.sy = 1.0; M.shadow = True; M.noblur = False
        # contrechamp : la foule s'est tue (vue depuis les marches, devant les dortoirs)
        rev = [(E, XR, 0.0), (F1, XR - 32, 10.0), (F2, XR + 30, 6.0), (X[2], XR - 62, 40.0), (X[5], XR + 60, 46.0),
               (X[9], XR - 14, 74.0), (X[13], XR + 90, 80.0)]
        for a, x, d in rev:
            a.warp(x); a.d = d; a.face = 1
            a.pose(FACE.get(a.char, 'neutre_face'))
        E.pose('neutre_face')
        groupe(*[a for a, _, _ in rev], duree=70, pousse=1.03, marge=0.1, label='#20 tous se taisent')
        yield 64
        # ======================================================== #21 : le Maître parle (ramené au premier plan pour le gros plan)
        M.warp(0.0, 0.0); M.d = 0.0; M.face = 1; M.pose('face_camera')
        gp(M, taille=0.8, duree=230, pousse=1.05, label='#21 le Maître')
        yield 10
        yield from F.L(21, geste='parle_main_levee', fps=4, apres='face_camera')
        # ======================================================== #22 : il observe les deux moqueurs
        M.face = -1; M.pose('blase')
        gp(M, taille=0.8, duree=50, label='#22 il les observe')
        yield 40
        F1.pose('gene_sueur'); F2.pose('gene_se_gratte_la_tete')
        F1.warp(XR - 20); F1.d = 0.0; F2.warp(XR + 22); F2.d = 0.0
        deux(F1, F2, duree=60, pousse=1.03, label='#22 les moqueurs')
        seul(F1, F2)
        yield 50
        # ======================================================== #23
        M.face = -1; M.pose('bras_croises')
        gp(M, taille=0.8, duree=130, label='#23 le Maître')
        yield 6
        yield from F.L(23)
        # ======================================================== #24 : aparté d'Evan (petite police, à voix basse)
        E.warp(XR); E.d = 0.0; E.face = 1; E.pose('neutre_face')
        gp(E, taille=0.78, duree=90, label='#24 aparté')
        yield 8
        yield from F.L(24, size=88, pause=6)
        # ======================================================== #25 : « Celui qui vient de parler… »
        M.face = -1; M.pose('neutre')
        gp(M, taille=0.8, duree=120, label='#25 le Maître le désigne')
        yield 8
        M.pose('pointe_du_doigt')
        yield 4
        yield from F.L(25)
        # toute la foule se tourne vers Evan
        E.warp(XR); E.d = 0.0; E.pose('neutre_face'); E.face = 1
        tourne = [(F1, XR - 32, 8.0, 1, 'neutre_profil'), (F2, XR + 30, 6.0, -1, 'neutre_3_4_calme'),
                  (X[2], XR - 62, 40.0, 1, 'neutre_profil'), (X[5], XR + 60, 44.0, -1, 'neutre_profil'),
                  (X[9], XR - 16, 74.0, 1, 'neutre_3_4_calme'), (X[13], XR + 88, 78.0, -1, 'neutre_profil')]
        for a, x, d, fc, p in tourne:
            a.warp(x); a.d = d; a.face = fc; a.pose(p if p in a.sh.anims else FACE.get(a.char))
        groupe(E, *[a for a, _, _, _, _ in tourne], duree=40, pousse=1.02, marge=0.1, label='#25 tous le regardent')
        son('combat/whoosh/whoosh_vetement_01', 0.25)
        yield 34
        # ======================================================== #26 : « Putain. »
        E.pose('choque_face')
        gp(E, taille=0.82, duree=110, pousse=1.04, label='#26 Putain.')
        D.mark('putain')
        yield 10
        yield from F.L(26, pause=0)
        yield 42
        D.mark('fin')
        F.fin()
        yield D.N

    D.run(main())
    m = D.marks
    fin = m.get('fin', D.N)
    cles = [(0, -5.0), (m.get('mus', 0) + 150, -5.0), (m.get('mus', 0) + 200, -11.0)]
    if 'gene0' in m: cles += [(m['gene0'] - 2, -11.0), (m['gene0'] + 4, -24.0), (m['gene1'], -24.0), (m['gene1'] + 10, -11.0)]
    if 'maitre' in m: cles += [(m['maitre'] - 10, -11.0), (m['maitre'] + 60, -42.0)]
    if 'putain' in m: cles += [(m['putain'] + 20, -42.0), (m['putain'] + 34, -8.0)]
    kit.musique(D, MP3, debut_s=0.0, db=0.0, fondu_in=1.5, fondu_out=1.2, cles=sorted(cles))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(110.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0, final=True)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 18))
