"""SCÈNE 23 « Merci d'avoir regardé ! » (story/structure.md §4, 29:48 -> 30:38, fiche 50 s).

1. Le carton de fin dans SON style (analysis/ref_serveur.md §4.5 : fond « vagues de particules » bleu / vert, texte blanc à
   gros contour noir, Montserrat Medium, petit Evan en bas au centre qui fait un pouce levé) : « merci d'avoir regardé! »
   -> « et des gros merci / à tout le serveur! » -> « je vous aime! » (9 s).
2. Le générique sur son propre fond (≈ 31 s, pages de 2,5 à 5,5 s, fondus courts) : le titre ; la distribution (les neuf
   persos, NOMS DU SERVEUR seulement, leur image du catalogue, leur rôle) ; les musiques (crédit Soundimage « Music by Eric
   Matyas, www.soundimage.org » DANS la vidéo, comme l'exige sa licence) ; les bruitages (auteurs CC-BY, puis CC0, et
   « Sound effects: Eric Matyas ») rassemblés depuis out/film/sNN_credits.txt + les sons de cette scène ; voix, sprites,
   polices (assets/fonts/CREDITS-POLICES.txt), décors.
3. Post-générique dans la corbeille (decor_cyber 'corbeille', lumière 'voile') : la tête de Metallix flotte, éteinte ; à
   côté, la bulle « Erzo (02:14) : message supprimé ». Un œil rouge se rallume. « Metallix est en train d'écrire… »
   -> « Metallix: Erzo. Ton message de 2 h du mat. » (la bulle grésille : « message restauré »). Erzo, très loin :
   « NOOON !!! » Noir.

Aucun combat (0 contact). Musique : « Techno Celebration » (Eric Matyas, Soundimage) sur le carton et le générique, silence
(+ souffle de la corbeille) pour le post-générique. Briques : engine/s23_merci.py.

  python3 -I scenes/s23_merci.py            -> out/film/s23.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s23_merci.py build      construction + timeline + crédits
  python3 -I scenes/s23_merci.py png [f …]  images de contrôle
"""
import os, sys, glob, re, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, ui, paths, sprites, decor_cyber as dc
from engine import s23_merci as m23
from engine import s01_supprime  # noqa: F401  (enregistre l'interface 's01_ecrit' : « Metallix est en train d'écrire… »)
from engine.gfx import W, H

kit.TEMPO_DIALOGUE = 1.3
kit.PAUSE_DIALOGUE = 15

NOM = 's23'
FPS = 30
GRADE_CORB = dict(kit.GRADE_BG, sat=0.92, mul=(0.86, 0.86, 0.88))      # comme la corbeille de la scène 18

# ------------------------------------------------------------------ temps (images)
CARTES = [(0, 96, ["merci d'avoir regardé!"]),
          (96, 186, ['et des gros merci', 'à tout le serveur!']),
          (186, 270, ['je vous aime!'])]
F_GEN = 270
PAGES_S = [2.6, 5.6, 4.2, 3.6, 4.2, 4.2, 4.2, 4.4]             # titre, distribution, musiques ×3, bruitages ×2, et aussi
F_POST = F_GEN + int(round(sum(PAGES_S) * FPS))

# sons de cette scène (pour le générique et les crédits)
SONS = {'vent': 'ambiance/vent/vent_sifflement_interieur_01', 'debris': 'puissance/debris/retombee_debris_01',
        'gresil': 'tech/glitch/interference_hf_05', 'servo': 'tech/servos/servo_petit_20deg',
        'clavier': 'tech/clavier/clavier_rapide_03', 'gsm': 'tech/glitch/interference_gsm_02',
        'souffle': 'puissance/vent/souffle_bref_02'}

# ------------------------------------------------------------------ musiques du film (vérifiées contre les crédits des scènes)
SOUNDIMAGE = ["Chillin' With My Friends", 'Security Breach', "They're Here", 'A Sad Goodbye', 'Careless Summer', 'Techno Celebration']
PABLO = ['Vilified', 'Deliciously Sour', 'Orbital Colossus', 'Leap Into Eternity', 'ArcLight', 'Heroic Demise', 'Dream Raid']
AUTRES = [('Alexandr Zhelanov', ['Rise of Spirit', 'Heroic Minority'], 'CC-BY 3.0'),
          ('Zander Noriega', ['Perpetual Tension'], 'CC-BY 3.0'),
          ('Patrick de Arteaga', ['I Miss You'], 'CC-BY 4.0'),
          ('Joth', ['Cyberpunk Moonlight Sonata'], 'CC0'),
          ('Gichco (obscure music)', ['Sad orchestral theme'], 'CC0')]
FINAL = 'Hide & Seek V2 (Rage Mode) x Shock The World'
IGNORE = ('Chaos et feu', 'Evan & Erzo vs Metallix')


def _verifie_musiques(D):
    connus = [t.lower() for t in SOUNDIMAGE + PABLO + [x for a in AUTRES for x in a[1]] + [FINAL]]
    for fn in sorted(glob.glob(os.path.join(paths.OUT, 'film', 's[0-9][0-9]_credits.txt'))):
        if os.path.basename(fn).startswith(NOM): continue
        sec = ''
        for L in open(fn, encoding='utf-8'):
            if L.strip() and not L.startswith(' '): sec = L
            if not sec.startswith('MUSIQUE'): continue
            for m in re.finditer(r'«\s*([^»]+?)\s*»', L):
                t = m.group(1).strip()
                if t in IGNORE: continue
                if not any(k in t.lower() or t.lower() in k for k in connus):
                    kit.avertir(D, f'générique : musique « {t} » ({os.path.basename(fn)}) absente du générique')


# ------------------------------------------------------------------ bruitages : auteurs rassemblés
ALIAS = {'bart (Bart Kelsey)': 'Bart Kelsey', 'AntumDeluge (Jordan Irwin)': 'Jordan Irwin (AntumDeluge)',
         'Still North Media (Ben Jaszczak et Brian Nelson)': 'Still North Media'}


def _nom_auteur(a):
    a = a.split(' — ')[0].strip()
    a = ALIAS.get(a, a)
    a = re.sub(r',\s*(publié|adapté|d’après|d\'après)\b.*$', '', a)
    a = re.sub(r'\s*\((?:[^()]*(?:www\.|freesound|Berklee|échantillons|publié|BigSoundBank|avec )[^()]*)\)', '', a).strip()
    a = ALIAS.get(a, a)
    if a.startswith('CGEffex'): a = 'CGEffex / congusbongus'
    return a


def _auteurs_sons():
    """{auteur: {licences}} de tous les bruitages et voix du film (crédits des autres scènes + sons de celle-ci)"""
    res = {}
    cur = None
    for fn in sorted(glob.glob(os.path.join(paths.OUT, 'film', 's[0-9][0-9]_credits.txt'))):
        if os.path.basename(fn).startswith(NOM): continue
        for L in open(fn, encoding='utf-8'):
            m = re.match(r'\s+auteur : (.+?) — pack : ', L)
            if m: cur = m.group(1); continue
            m = re.match(r'\s+licence : (.+?) — source : ', L)
            if m and cur:
                res.setdefault(cur, set()).add(m.group(1)); cur = None
    cat = kit.catalogue_sons()
    for k in SONS.values():
        e = cat.get(k) or {}
        if e.get('auteur'): res.setdefault(e['auteur'], set()).add(e.get('licence', ''))
    out = {}
    for a, ls in res.items():
        n = _nom_auteur(a)
        if 'soundimage' in a.lower() or 'Eric Matyas' in a: n = 'Eric Matyas'
        if 'Joseph Sardin' in a:
            for extra in re.findall(r'(Kellian F\.|Yoann B\.|Axeline T\.)', a): out.setdefault(extra, set()).update(ls)
            n = 'Joseph Sardin'
        out.setdefault(n, set()).update(ls)
    return out


# ------------------------------------------------------------------ mise en page du générique
SAFE_Y0, SAFE_Y1 = 175, 1010
STY = {'h2': ('montbold', 46, '#ffd23c', 4), 'n': ('montm', 42, '#ffffff', 4), 'p': ('montm', 33, '#c9d3f2', 3),
       'si': ('montbold', 50, '#b5f77b', 5)}


def _wrap(items, fname, size, maxw, sep=' · '):
    lines, cur = [], ''
    for it in items:
        c = it if not cur else cur + sep + it
        if ui.text_w(c, fname, size) > maxw and cur:
            lines.append(cur); cur = it
        else:
            cur = c
    if cur: lines.append(cur)
    return lines


def _page(titre, blocs):
    """blocs : [(style, texte)] | ('gap', px) | ('cols', noms, ncols, style) -> commandes de dessin"""
    cmds = [('t', titre, W / 2, 105, 'montb', 70, '#b5f77b', 6, '#000000', 'cm')]
    # hauteur totale, puis réduction si besoin
    def haut(k):
        h = 0
        for b in blocs:
            if b[0] == 'gap': h += b[1] * k
            elif b[0] == 'cols':
                n = math.ceil(len(b[1]) / b[2]); h += n * STY[b[3]][1] * k * 1.42
            else: h += STY[b[0]][1] * k * 1.42
        return h
    k = min(1.0, (SAFE_Y1 - SAFE_Y0) / max(1.0, haut(1.0)))
    y = SAFE_Y0 + max(0.0, (SAFE_Y1 - SAFE_Y0 - haut(k)) / 2)
    for b in blocs:
        if b[0] == 'gap': y += b[1] * k; continue
        if b[0] == 'cols':
            names, nc, st = b[1], b[2], b[3]
            fname, size, fill, stroke = STY[st]; size = int(size * k)
            n = math.ceil(len(names) / nc)
            colw = W * 0.86 / nc
            for i, nm in enumerate(names):
                c, r = i // n, i % n
                x = W * 0.07 + colw * (c + 0.5)
                cmds.append(('t', nm, x, y + (r + 0.5) * size * 1.42, fname, size, fill, stroke, '#000000', 'cm'))
            y += n * size * 1.42
            continue
        fname, size, fill, stroke = STY[b[0]]; size = int(size * k)
        cmds.append(('t', b[1], W / 2, y + size * 0.71, fname, size, fill, stroke, '#000000', 'cm'))
        y += size * 1.42
    return cmds


ROLES = [('evan', 'le proprio'), ('ink', 'le fondateur'), ('ashura', 'staff'), ('luna', 'staff'), ('erzo', 'ancien staff'),
         ('hanane', 'la créatrice'), ('sasaki', 'membre'), ('darky', 'membre'), ('metallix', 'le hacker')]


def _page_distribution():
    cmds = [('t', 'AVEC', W / 2, 92, 'montb', 70, '#b5f77b', 6, '#000000', 'cm')]
    Z = 4.4                                          # pixels d'écran par unité du monde (mêmes proportions que le film)
    for i, (key, role) in enumerate(ROLES):
        c, r = i % 3, i // 3
        x = W * (0.2 + 0.3 * c)
        yp = 318 + r * 280
        cat = json.load(open(os.path.join(paths.ROOT, 'catalogue', f'{key}.json'), encoding='utf-8'))
        gk = cat.get('meilleure_pose_dialogue')
        sh = sprites.sheet(key)
        regarde = cat.get('regarde_par_defaut', 'D')
        voulu = 'D' if c == 0 else ('G' if c == 2 else regarde)       # les colonnes de côté regardent vers le centre
        cmds.append(('s', key, gk, x, yp, Z * sh.scale, regarde != voulu))
        nom, fill, stroke = ui.SUB[key]
        if kit._lum(fill) < 0.5 and kit._lum(stroke) < 0.3:          # nom foncé à contour noir : pastille lavande dessous
            cmds.append(('pill', x, yp + 42, ui.text_w(nom, 'montm', 54) + 60, 74, '#e8d8e2', 0.85))
        cmds.append(('t', nom, x, yp + 40, 'montm', 54, fill, 7, stroke, 'cm'))
        cmds.append(('t', role, x, yp + 86, 'montm', 32, '#e6ecff', 4, '#000000', 'cm'))
    return cmds


def pages():
    au = _auteurs_sons()
    ccby = sorted([a for a, ls in au.items() if any('BY' in l for l in ls) and a != 'Eric Matyas'], key=str.lower)
    cc0 = sorted([a for a, ls in au.items() if a not in ccby and a != 'Eric Matyas'], key=str.lower)
    mx = W * 0.84
    P = []
    P.append([('t', 'LE GRAND RAID', W / 2, H * 0.42, 'montb', 150, '#ffffff', 12, '#000000', 'cm'),
              ('t', 'un film en sprites, fait pour le serveur', W / 2, H * 0.60, 'montm', 50, '#d7efe4', 5, '#000000', 'cm')])
    P.append(_page_distribution())
    P.append(_page('MUSIQUES', [('si', 'Music by Eric Matyas'), ('si', 'www.soundimage.org'), ('gap', 26)]
                   + [('n', l) for l in _wrap([f'« {t} »' for t in SOUNDIMAGE], 'montm', 42, mx)]
                   + [('gap', 26), ('p', 'Soundimage International Public License')]))
    P.append(_page('MUSIQUES', [('h2', 'Matthew Pablo — www.matthewpablo.com'), ('gap', 10)]
                   + [('n', l) for l in _wrap([f'« {t} »' for t in PABLO], 'montm', 42, mx)]
                   + [('gap', 22), ('p', 'CC-BY 3.0 — OpenGameArt.org')]))
    bl = []
    for a, ts, lic in AUTRES:
        bl += [('h2', a), ('n', ' · '.join(f'« {t} »' for t in ts) + f'  ({lic}, OpenGameArt.org)'), ('gap', 8)]
    bl += [('gap', 14), ('h2', 'Musique du final'), ('n', f'« {FINAL} »'), ('p', 'mashup de miranaevan (made with suno)')]
    P.append(_page('MUSIQUES', bl))
    P.append(_page('BRUITAGES', [('p', 'que de vrais enregistrements libres de droits : OpenGameArt.org, BigSoundBank.com, Soundimage.org'),
                                 ('gap', 14), ('h2', 'Licences CC-BY 3.0 / 4.0'), ('cols', ccby, 2, 'n'), ('gap', 18),
                                 ('si', 'Sound effects: Eric Matyas, www.soundimage.org')]))
    P.append(_page('BRUITAGES', [('h2', 'Domaine public (CC0)'), ('cols', cc0, 3, 'p')]))
    P.append(_page('ET AUSSI', [('h2', 'Petites voix'), ('n', 'les vrais enregistrements des vidéos du serveur'), ('gap', 12),
                                ('h2', 'Sprites'), ('n', 'les planches du pack (rips de fans, dont Ren « Foxx » Ramos)'), ('gap', 12),
                                ('h2', 'Polices (SIL Open Font License 1.1)'),
                                ('n', 'Montserrat (Julieta Ulanovsky et al.) · Anton · Bangers · VT323 · Share Tech Mono'), ('gap', 12),
                                ('h2', 'Décors en papier et effets'), ('n', 'peints par le moteur du film'), ('gap', 24),
                                ('p', 'détail des titres, liens et licences : fichiers de crédits du film')]))
    out, t = [], 0
    for cmds, d in zip(P, PAGES_S):
        n = int(round(d * FPS))
        out.append((t, t + n, cmds)); t += n
    return out, ccby, cc0


# ------------------------------------------------------------------ la scène
def build():
    D, S = kit.scene(images=F_POST + 345, vue=dict(kind='void', top='#000000'), etalonnage=False)
    D.post = dict(bloom=False, vignette=0.0)
    kit.musique(D, 'assets/music/libres/10_generique/techno_celebration.mp3', debut_s=0.0, db=0.0, fondu_in=0.15, fondu_out=0.3,
                cles=[(0, 0), (F_POST - 40, 0), (F_POST - 2, -50), (F_POST + 400, -60)],
                credit='« Techno Celebration » by Eric Matyas www.soundimage.org (Soundimage International Public License : '
                       'crédit dans la vidéo, page « MUSIQUES » du générique)')
    _verifie_musiques(D)
    PG, ccby, cc0 = pages()
    D.kit['tl'].update(scene=23, titre="Merci d'avoir regardé !", generique=dict(
        pages=[dict(debut_image=F_GEN + a, fin_image=F_GEN + b) for a, b, _ in PG], auteurs_cc_by=ccby, auteurs_cc0=cc0,
        musiques=SOUNDIMAGE + PABLO + [x for a in AUTRES for x in a[1]] + [FINAL]))
    TETE = dict(x=150.0, y=58.0)
    BULLE = (205.0, 94.0)

    def coupe(plan, label, **kw):
        D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=plan, label=label, z=0))

    def main():
        # 1. le carton « merci d'avoir regardé! »
        D.ui('s23_carton', F_GEN, cards=CARTES, evan=dict(t0=96, images=['r28_6', 'r28_7', 'r28_8', 'r28_9'], fps=6, k=9))
        for a, b, lines in CARTES:
            coupe('carton', ' / '.join(lines))
            yield b - a
        # 2. le générique
        D.ui('s23_generique', F_POST - F_GEN, pages=PG, fondu=7)
        for a, b, _ in PG:
            coupe('generique', f'page {len(D.kit["tl"]["coupes"]) - len(CARTES) + 1}')
            yield b - a
        # 3. post-générique : la corbeille
        D.bg = dc.bg('corbeille', 'voile'); D.bg['grade'] = dict(GRADE_CORB)
        D.post = dict(grade=dict(kit.GRADE_POST), vignette=0.6)
        tete = D.fx('s23_tete', 400, 'over', x=TETE['x'], y=TETE['y'], k=1.0, ang=-14.0, bulle=BULLE, bulle_h=11.0,
                    oeil=10 ** 6, glitch=10 ** 6)
        tete['keep'] = True
        kit.sfx(D, SONS['vent'], 0.35, dur=12.4, fi=0.4, fo=0.3)
        # 3a. plan large (≤ 2 s) : le radeau, le vide, la tête qui flotte au loin
        kit._coupe(D, 'large', 'corbeille large', 95.0, (0.86 - 0.5) * H / 3.0, 3.0, 34.0, 52, True, 1.04)
        dc.effrite(D, 52, intensite=0.8)
        dc.premier_plan(D, 52)
        kit.sfx(D, SONS['debris'], 0.25, f=D.f + 8)
        yield 50
        # 3b. la tête éteinte et la bulle d'Erzo
        kit._coupe(D, 'moyen', 'tête + bulle', 178.0, 76.0, 8.5, 34.0, 66, True, 1.03)
        yield 66
        # 3c. gros plan : l'œil se rallume, « Metallix est en train d'écrire… »
        kit._coupe(D, 'gros', 'tête GP', TETE['x'] + 1.0, TETE['y'] - 1.0, 24.0, 34.0, 80, True, 1.05)
        yield 18
        tete['p']['oeil'] = D.f - tete['t0']
        kit.sfx(D, SONS['gresil'], 0.55, at=TETE['x'])
        kit.sfx(D, SONS['servo'], 0.5, f=D.f + 16, at=TETE['x'])
        yield 26
        ecrit = D.ui('s01_ecrit', 36)
        kit.sfx(D, SONS['clavier'], 0.4, dur=1.15, fo=0.15)
        yield 36
        # 3d. plan à deux (tête + bulle) : la réplique ; la bulle grésille -> « message restauré »
        kit._coupe(D, 'moyen', 'tête + bulle (réplique)', 180.0, 68.0, 8.0, 34.0, 120, True, 1.04)
        n = kit.replique(D, 'metallix', 'Erzo. Ton message de 2 h du mat.', pos='bas')
        yield 40
        tete['p']['glitch'] = D.f - tete['t0']
        kit.sfx(D, SONS['gsm'], 0.45, dur=0.6, fo=0.15, at=BULLE[0])
        yield n - 40
        # 3e. Erzo, très loin : « NOOON !!! » (la caméra recule d'un coup dans le vide) ; noir
        kit._coupe(D, 'large', 'corbeille, le cri', 130.0, 70.0, 5.0, 34.0, 18, False, 1.0)
        D.cam.to(18, 'out', z=3.0, cy=(0.84 - 0.5) * H / 3.0, cx=120.0)      # pas plus loin : le haut du décor s'arrête là
        kit.sfx(D, SONS['souffle'], 0.4)
        nn = kit.replique(D, 'erzo', 'NOOON !!!', pos='cri', vol=0.8, voile=False)
        yield 30
        # noir (coupe sèche), le cri finit sur le noir
        D.bg = dict(kind='void', top='#000000'); D.post = dict(bloom=False, vignette=0.0)
        D.stop_fx(tete)
        coupe('noir', 'noir')
        yield D.N - D.f
    D.run(main())
    return D


if __name__ == '__main__':
    kit.run(build, NOM, workers=1, fondu=(0, 0), titre="Scène 23 — Merci d'avoir regardé !")
