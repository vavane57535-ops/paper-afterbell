#!/usr/bin/env python3
"""Formes super du film 2 par RECOLORATION au pixel de planches existantes (aucun redimensionnement, aucun flou).

Usage : python3 -I tools/film2_formes.py [clé…]        (sans argument : toutes les formes)
        python3 -I tools/film2_formes.py --review [clé…]  (régénère aussi analysis/catalogue_review/<clé>_formes.png)

Pour chaque forme : assets/sprites/<clé>/ = copie du dossier source (boxes.json, contact_*.png, mêmes ids)
avec sheet_rgba.png recoloré ; catalogue/<clé>.json = copie du catalogue source avec key/perso/dossier_sprites/planche
adaptés. Si le catalogue source n'existe pas encore (darkevan, darkashura en cours d'écriture), la copie est SAUTÉE
avec un message : relancer le script plus tard.

Méthode : les planches sont en palette (quelques dizaines de couleurs) ; on calcule une table couleur -> couleur
(règles par plages de teinte / saturation / luminosité propres à chaque perso), appliquée à tous les pixels opaques.
Contours (noir ou quasi noir), peau, yeux, gants, chaussures ne sont pas touchés. La fourrure est remappée sur une
rampe de 5 tons (ombre profonde -> ombre -> base -> clair -> reflet) selon sa luminosité d'origine.
Cas particulier Erzo : ses chaussures partagent la palette rouge de la fourrure ; les zones rouges des chaussures sont
repérées par composantes connexes (petites zones rouges collées à la semelle/sangle blanche, aux chaussettes vertes ou
à la boucle jaune) et gardent leur rouge.
"""
import colorsys, json, os, shutil, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'assets', 'sprites')
CAT = os.path.join(ROOT, 'catalogue')
REV = os.path.join(ROOT, 'analysis', 'catalogue_review')


def lum(c):
    r, g, b = c
    return 0.299 * r + 0.587 * g + 0.114 * b


def ramp(points, x):
    """points = [(x0, (r,g,b)), …] croissants ; interpolation linéaire, bornée."""
    if x <= points[0][0]: return points[0][1]
    for (x0, c0), (x1, c1) in zip(points, points[1:]):
        if x <= x1:
            t = (x - x0) / float(x1 - x0)
            return tuple(int(round(a + (b - a) * t)) for a, b in zip(c0, c1))
    return points[-1][1]


def hsv(c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255.0 for x in c))
    return h * 360.0, s, v * 255.0


# ---------------------------------------------------------------- règles de couleur par forme
# OR de Super Evan : jaune doré, ombres orangées, reflets presque blancs.
OR_EVAN = dict(prof=(214, 128, 22), ombre=(242, 174, 34), base=(255, 214, 58), clair=(255, 238, 132), reflet=(255, 251, 214))


def regle_superevan(c):
    r, g, b = c
    mx, mn = max(c), min(c)
    h, s, v = hsv(c)
    # fourrure sombre (8,8,12) (12,12,20) (20,20,33) + variantes gris-bleu sombres des autres rangées
    if 7 < mx <= 72 and b >= r - 3 and g <= max(r, b) + 4 and (mx - mn) <= max(14, int(mx * 0.62)) and not (r == 0 and g == 0):
        L = lum(c)
        return ramp([(8.5, OR_EVAN['prof']), (13.5, OR_EVAN['ombre']), (21.5, OR_EVAN['base']),
                     (40, OR_EVAN['clair']), (62, OR_EVAN['reflet'])], L)
    # auras / bannières magenta-violet de la forme sombre -> aura dorée (une aura violette jurerait)
    if 280 <= h <= 335 and s >= 0.3 and v >= 20:
        L = lum(c)
        return ramp([(10, (150, 70, 6)), (35, (214, 128, 22)), (70, (246, 184, 40)), (120, (255, 226, 90)),
                     (170, (255, 246, 170))], L)
    return None


OR_ASHURA = [(26, (194, 132, 30)), (32, (226, 172, 46)), (48, (250, 222, 94)), (64, (255, 242, 156)),
             (90, (255, 252, 220))]


def regle_superashura(c):
    r, g, b = c
    mx, mn = max(c), min(c)
    # fourrure gris neutre 32 / 43 / 48 / 64 / 67 / 89
    if 22 <= mx <= 100 and mx - mn <= 6:
        return ramp(OR_ASHURA, lum(c))
    # rayures rouges sombres de la forme Dark : ravivées comme les rouges des sprites Super de la planche
    # (nuancier (255,53,53) / (198,26,1) / (129,16,1)), sinon elles virent au brun sur l'or pâle
    ROUGES = {(71, 0, 0): (129, 16, 1), (91, 11, 11): (176, 21, 12), (112, 0, 0): (176, 21, 12),
              (155, 0, 0): (220, 36, 20), (154, 0, 5): (220, 36, 20), (176, 21, 21): (255, 53, 53)}
    return ROUGES.get(c)


def regle_superink(c):
    r, g, b = c
    h, s, v = hsv(c)
    if c == (224, 224, 224):
        return (255, 253, 232)
    # corps lavande (torse, bras, jambes ; les gants partagent ces tons) -> blanc crème, sinon corps gris sous tête dorée
    if c == (192, 192, 224):
        return (255, 248, 222)
    if c == (160, 160, 192):
        return (236, 214, 160)
    # fourrure gris-bleu (176,193,205) (126,139,153) ; le lavande des gants (teinte 240) et le contour (96,96,128) restent
    if 195 <= h <= 218 and 0.05 <= s <= 0.3 and 110 <= v <= 235:
        return ramp([(110, (214, 170, 84)), (140, (236, 200, 110)), (190, (255, 238, 168)), (235, (255, 250, 222))], v)
    return None


def regle_hypererzo(c):
    r, g, b = c
    h, s, v = hsv(c)
    if (h <= 14 or h >= 350) and s >= 0.85 and v >= 95 and g <= 60:
        return ramp([(100, (212, 104, 156)), (112, (218, 116, 166)), (184, (244, 168, 204)), (248, (255, 226, 238))], v)
    return None


def regle_superhanane(c):
    r, g, b = c
    h, s, v = hsv(c)
    if 70 <= h <= 145 and s >= 0.55 and v >= 60:
        return ramp([(40, (90, 175, 0)), (63, (150, 216, 0)), (106, (212, 250, 28)), (160, (246, 255, 110)),
                     (176, (255, 255, 190)), (230, (255, 255, 224))], lum(c))
    return None


ROUGES_ERZO = {(248, 32, 0), (184, 0, 0), (112, 0, 0), (248, 56, 0), (104, 0, 0)}
BLANCS_ERZO = {(248, 248, 248), (176, 176, 176), (112, 112, 112), (184, 184, 184)}
SIGNE_CHAUSSURE = {(0, 168, 16), (112, 248, 0), (248, 216, 0), (248, 200, 0)}
EXCLU_CHAUSSURE = {(32, 64, 248), (248, 248, 152)}          # iris bleu, museau : jamais près d'une chaussure


def masque_chaussures_erzo(a, boxes):
    """Pixels rouges des chaussures d'Erzo (à garder rouges)."""
    from scipy import ndimage
    keep = np.zeros(a.shape[:2], bool)
    rgb = a[..., :3].astype(np.int32)
    code = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
    op = a[..., 3] > 0
    enc = lambda S: np.array([(x << 16) | (y << 8) | z for x, y, z in S])
    rouge = np.isin(code, enc(ROUGES_ERZO)) & op
    blanc = np.isin(code, enc(BLANCS_ERZO)) & op
    signe = np.isin(code, enc(SIGNE_CHAUSSURE)) & op
    exclu = np.isin(code, enc(EXCLU_CHAUSSURE)) & op
    k8 = np.ones((3, 3), bool)
    for bx in boxes:
        sl = (slice(bx['y'], bx['y'] + bx['h']), slice(bx['x'], bx['x'] + bx['w']))
        R, W, S, X = rouge[sl], blanc[sl], signe[sl], exclu[sl]
        if not R.any(): continue
        # petites zones blanches/grises = sangles et semelles (les gants et le croissant du torse sont gros)
        lw, nw = ndimage.label(W, structure=k8)
        tailles = np.bincount(lw.ravel())
        petit_blanc = (lw > 0) & (tailles[lw] <= 16)
        lr, nr = ndimage.label(R)  # 4-connexité
        for i in range(1, nr + 1):
            comp = lr == i
            n = int(comp.sum())
            if n > 36: continue
            voisin = ndimage.binary_dilation(comp, structure=k8) & ~comp
            if (voisin & X).any(): continue
            dilat2 = ndimage.binary_dilation(comp, structure=k8, iterations=2)
            if (voisin & S).any() or ((voisin & petit_blanc).sum() >= 2 and (dilat2 & petit_blanc).sum() >= 4):
                keep[sl] |= comp
    return keep


FORMES = {
    'superevan': dict(source='darkevan', perso='Super Evan', base='Evan', regle=regle_superevan,
                      palette='or : ombre profonde (214,128,22) / ombre (242,174,34) / base (255,214,58) / clair (255,238,132) / reflet (255,251,214) ; auras violettes -> dorées',
                      echantillon=['r1_0', 'r2_14', 'r2_17', 'r3_15', 'r4_6', 'r5_13', 'r8_16', 'r9_19', 'r6_7', 'r2_12']),
    'superashura': dict(source='darkashura', perso='Super Ashura', base='Ashura', regle=regle_superashura,
                        palette='or pâle / jaune citron : (194,132,30) / (226,172,46) / (250,222,94) / (255,242,156) / (255,252,220) ; rayures rouges conservées et ravivées (129,16,1)/(176,21,12)/(255,53,53)',
                        echantillon=['r1_0', 'r1_8', 'r1_14', 'r2_6', 'r2_15', 'r3_10', 'r3_41', 'r3_62', 'r3_120', 'r40_0']),
    'superink': dict(source='ink', perso='Super Ink', base='Ink', regle=regle_superink,
                     palette='blanc / or pâle : (214,170,84) / (236,200,110) / (255,238,168) / (255,250,222) ; corps et gants lavande -> crème (236,214,160)/(255,248,222) ; marques cyan et contour conservés',
                     echantillon=['r0_0', 'r1_6', 'r2_3', 'r3_0', 'r3_10', 'r4_5', 'r4_13', 'r6_8', 'r8_10', 'r9_4']),
    'hypererzo': dict(source='erzo', perso='Hyper Erzo', base='Erzo', regle=regle_hypererzo, chaussures=True,
                      palette='blanc rosé : ombre profonde (212,104,156) / ombre (244,168,204) / base (255,226,238) ; gants blancs et chaussures rouges conservés',
                      echantillon=None),
    'superhanane': dict(source='hanane', perso='Super Hanane', base='Hanane', regle=regle_superhanane,
                        palette='vert-or électrique : (90,175,0) / (150,216,0) / (212,250,28) / (246,255,110) / (255,255,190)',
                        echantillon=['r0_0', 'r1_2', 'r2_0', 'r3_0', 'r3_6', 'r4_0', 'r4_3', 'r5_6', 'r7_4', 'r8_3']),
}


def recolorer(key):
    F = FORMES[key]
    src = os.path.join(SPR, F['source'])
    a = np.array(Image.open(os.path.join(src, 'sheet_rgba.png')).convert('RGBA'))
    boxes = json.load(open(os.path.join(src, 'boxes.json')))['boxes']
    op = a[..., 3] > 0
    rgb = a[..., :3].astype(np.int32)
    code = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
    uniq = np.unique(code[op])
    table = {}
    for u in uniq:
        c = (int(u) >> 16, (int(u) >> 8) & 255, int(u) & 255)
        n = F['regle'](c)
        if n is not None and n != c: table[int(u)] = n
    out = a.copy()
    if table:
        ks = np.array(sorted(table)); vs = np.array([table[k] for k in ks], np.uint8)
        idx = np.searchsorted(ks, code)
        idx[idx >= len(ks)] = 0
        hit = op & (ks[idx] == code)
        if F.get('chaussures'):
            hit &= ~masque_chaussures_erzo(a, boxes)
        out[..., :3][hit] = vs[idx[hit]]
    dst = os.path.join(SPR, key)
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(src):
        if f != 'sheet_rgba.png' and os.path.isfile(os.path.join(src, f)):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
    Image.fromarray(out, 'RGBA').save(os.path.join(dst, 'sheet_rgba.png'), optimize=True)
    with open(os.path.join(dst, 'FORME.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"{F['perso']} = recoloration au pixel de assets/sprites/{F['source']}/sheet_rgba.png "
                 f"par tools/film2_formes.py ; boxes.json et ids identiques à la source.\n"
                 f"Les contact_*.png sont ceux de la source (non recolorés).\nPalette : {F['palette']}\n")
    print(f'{key}: planche recolorée ({len(table)} couleurs remappées) -> assets/sprites/{key}/sheet_rgba.png')
    return a, out, boxes


def catalogue(key):
    F = FORMES[key]
    sp = os.path.join(CAT, F['source'] + '.json')
    if not os.path.exists(sp):
        print(f"{key}: catalogue source catalogue/{F['source']}.json ABSENT -> copie du catalogue sautée "
              f"(relancer « python3 -I tools/film2_formes.py {key} » quand il existera)")
        return False
    try:
        c = json.load(open(sp, encoding='utf-8'))
    except Exception as ex:
        print(f"{key}: catalogue source catalogue/{F['source']}.json illisible ({ex}) -> copie sautée, relancer plus tard")
        return False
    c['perso'] = F['perso']
    c['perso_base'] = F['base']
    c['key'] = key
    c['dossier_sprites'] = f'assets/sprites/{key}'
    c['planche'] = f"assets/sprites/{key}/sheet_rgba.png (recoloration de {c.get('planche', F['source'])})"
    c['forme_de'] = F['source']
    c['notes'] = (f"FORME {F['perso'].upper()} : catalogue copié de catalogue/{F['source']}.json par tools/film2_formes.py "
                  f"(mêmes ids, mêmes animations ; seules les couleurs changent : {F['palette']}). "
                  f"Ne pas éditer à la main : modifier la source puis relancer le script. ") + (c.get('notes') or '')
    with open(os.path.join(CAT, key + '.json'), 'w', encoding='utf-8') as fh:
        json.dump(c, fh, ensure_ascii=False, indent=1)
    print(f'{key}: catalogue écrit -> catalogue/{key}.json')
    return True


def echantillon_auto(boxes, n=10):
    """Choisit n sprites de taille « perso » répartis sur la planche."""
    hs = sorted(b['h'] for b in boxes)
    med = hs[len(hs) // 2]
    ok = [b for b in boxes if 0.8 * med <= b['h'] <= 1.6 * med and b['w'] >= 12]
    step = max(1, len(ok) // n)
    return [b['id'] for b in ok[::step]][:n]


def planche_controle(key, a, out, boxes, ids=None, s=6):
    from PIL import ImageDraw, ImageFont
    B = {b['id']: b for b in boxes}
    ids = [i for i in (ids or []) if i in B] or echantillon_auto(boxes)
    try:
        fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
    except Exception:
        fnt = ImageFont.load_default()
    A, O = Image.fromarray(a, 'RGBA'), Image.fromarray(out, 'RGBA')
    rows = []
    for i in ids:
        b = B[i]; box = (b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h'])
        rows.append((i, A.crop(box).resize((b['w'] * s, b['h'] * s), Image.NEAREST),
                     O.crop(box).resize((b['w'] * s, b['h'] * s), Image.NEAREST)))
    # deux colonnes de paires (source | recoloration)
    half = (len(rows) + 1) // 2
    cols = [rows[:half], rows[half:]]
    cw = [max([r[1].width for r in col] or [0]) for col in cols]
    W = sum(2 * w + 60 for w in cw) + 20
    H = max(sum(r[1].height + 24 for r in col) for col in cols) + 40
    pg = Image.new('RGBA', (W, H), (96, 100, 112, 255)); d = ImageDraw.Draw(pg)
    d.text((10, 8), f"{FORMES[key]['perso']} : source {FORMES[key]['source']} (gauche) -> {key} (droite), x{s}", fill=(255, 255, 255), font=fnt)
    x = 10
    for col, w in zip(cols, cw):
        y = 34
        for i, im0, im1 in col:
            d.text((x, y), i, fill=(255, 230, 120), font=fnt)
            for k, im in enumerate((im0, im1)):
                bg = Image.new('RGBA', im.size, (150, 156, 170, 255)); bg.alpha_composite(im)
                pg.alpha_composite(bg, (x + k * (w + 10), y + 18))
            y += im0.height + 24
        x += 2 * w + 60
    os.makedirs(REV, exist_ok=True)
    p = os.path.join(REV, f'{key}_formes.png')
    pg.convert('RGB').save(p)
    print(f'{key}: planche de contrôle -> analysis/catalogue_review/{key}_formes.png')


def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    review = '--review' in sys.argv
    keys = args or list(FORMES)
    for k in keys:
        if k not in FORMES:
            print(f'clé inconnue : {k} (connues : {", ".join(FORMES)})'); continue
        a, out, boxes = recolorer(k)
        catalogue(k)
        if review:
            planche_controle(k, a, out, boxes, FORMES[k]['echantillon'])


if __name__ == '__main__':
    main()
