"""KIT DE SCÈNE — les outils réutilisables de scenes/essai.py, rangés pour que chaque scène du film s'écrive vite et court.

Une scène = un fichier scenes/sNN_xxx.py qui définit build() (renvoie le Director) et appelle kit.run(build, 'sNN_xxx') :

    from engine import kit
    def build():
        D, S = kit.scene(15, vue='cour')                       # Director + Stage + décor étalonné + timeline
        E = kit.acteur(D, 'evan', -40, face=1)
        kit.musique(D, 'assets/music/libres/02_soiree_potes/deliciously_sour.mp3', debut_s=3, db=-3)
        def main():
            kit.plan_groupe(D, E, K, DK, duree=90)              # coupe + caméra douce
            yield kit.replique(D, 'darky', 'Bon. Qui a fait ça ?', pose='bras_ouverts_exaspere')
            ...
        D.run(main()); return D
    if __name__ == '__main__': kit.run(build, 'sNN_xxx')

  python3 -I scenes/sNN_xxx.py            construit, mixe, rend -> out/film/sNN_xxx.mp4 (+ _timeline.json, _credits.txt)
  python3 -I scenes/sNN_xxx.py build      construction + timeline + crédits (quelques secondes)
  python3 -I scenes/sNN_xxx.py mix        construction + mixage (out/film/sNN_xxx_mix.wav)
  python3 -I scenes/sNN_xxx.py png [f …]  images de contrôle pleine taille + planche-contact (sans f : une par plan et par réplique)

Règles tenues par le kit (CLAUDE.md, pack/docs/03 et 07) : noms du serveur à l'écran, sous-titres « Nom: texte » mesurés sur
ses vidéos (analysis/ref_serveur.md §2), petite voix du bon perso à l'image même du sous-titre (§3 : ink_1 et darky_4 refusés),
perso immobile = image fixe (le geste de parole est joué UNE fois puis retour à l'image fixe), sons refusés s'ils ne sont pas
dans un catalog.json ou s'ils sont marqués « a_eviter », musique baissée sous les VOIX seulement, -15 LUFS / < -1 dBTP mesurés
APRÈS l'encodage AAC. Documentation : engine/README.md, section « Kit de scène ».
"""
import os, sys, json, math, subprocess, glob
import numpy as np
from .director import Director, FPS
from .moves import Stage, voice_onset, voice_files
from .camera import Cam
from .gfx import W, H
from . import paths, ui, decor_ecole as de

OUT_FILM = os.path.join(paths.OUT, 'film')
WORK = os.path.join(paths.ROOT, 'work', 'kit')

# étalonnage « crépuscule » validé sur la scène d'essai (décor seul, puis toute l'image) et contour chaud des persos
GRADE_BG = dict(sat=1.22, con=1.55, mul=(0.74, 0.71, 0.74), curve=0.5, pivot=0.5, shadows=(16, -2, 0), highlights=(-12, 14, 22),
                floor=(0.5, 0.72, (30, 8, 18)))
GRADE_POST = dict(sat=1.0, mul=(1.16, 1.16, 1.16), curve=0.45, pivot=0.5)
RIM_CHAUD = dict(color='#ffc070', amt=0.6, light=(0.45, 1.0), width=1, halo=0.16, keep_outline=True)
VOILE = (232, 216, 226)         # lavande pâle (BGR) posée sur le DÉCOR seul sous un sous-titre foncé à contour noir

# petites voix (analysis/ref_serveur.md §3). ink_1 = bruitage du pouvoir d'Ink (PAS une voix) ; darky_4 = passage éclair
# d'Evan (douteux) : refusés. Sasaki, Metallix : vrais enregistrements de assets/sfx/voix/<perso> (moves.voice_files).
VOIX = {'evan': ['voix/evan_1', 'voix/evan_2'], 'erzo': ['voix/erzo_1'], 'hanane': ['voix/hanane_1'],
        'luna': ['voix/luna_2', 'voix/luna_1'], 'ashura': ['voix/ashura_1'], 'ink': ['voix/raven_1'],
        'darky': ['voix/darky_1', 'voix/darky_0603_2', 'voix/darky_0603_3']}
VOIX_INTERDITES = ('ink_1', 'darky_4')
PERSOS = ('evan', 'ink', 'ashura', 'luna', 'erzo', 'hanane', 'sasaki', 'darky', 'metallix')

# ------------------------------------------------------------------------------------------- catalogues de sons
_CAT = {}


def catalogue_sons():
    """{'combat/coups/coup_poing_moyen_01': entrée de catalog.json} pour tous les assets/sfx/**/catalog.json (sauf _raw)"""
    if _CAT: return _CAT
    for dp, dn, fn in os.walk(paths.SFX):
        if '_raw' in dp or 'catalog.json' not in fn: continue
        try:
            items = json.load(open(os.path.join(dp, 'catalog.json'), encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(items, list): continue
        for it in items:
            f = isinstance(it, dict) and it.get('fichier')
            if f: _CAT[os.path.splitext(f)[0]] = it
    return _CAT


def _cle_son(nom):
    """nom (clé de catalogue, chemin assets/sfx/…, avec ou sans extension) -> (clé, entrée ou None)"""
    k = os.path.splitext(nom)[0]
    if k.startswith('assets/sfx/'): k = k[len('assets/sfx/'):]
    elif os.path.isabs(k) and k.startswith(paths.SFX): k = os.path.relpath(k, paths.SFX)
    return k, catalogue_sons().get(k)


def sfx(D, nom, vol=1.0, at=None, f=None, pan=None, align=True, coup=None, tag=None, start=0.0, dur=None, fi=0.0, fo=0.0, rate=1.0):
    """bruitage réel calé à l'image f (défaut : maintenant). at = acteur ou x monde -> panoramique auto selon la position à
    l'écran ; align : le transitoire du fichier (impact_s du catalogue) tombe exactement sur f ; coup = puissance 2/3/4 (couche
    de coup : pré-mixée et mise au niveau de sa puissance) ; start/dur/fi/fo en secondes (extrait, fondus). Refuse un son hors
    catalogue ou marqué « a_eviter » (ton pur, sinus…)."""
    k, e = _cle_son(nom)
    if e is None: raise KeyError(f'son hors catalogue (assets/sfx/**/catalog.json) : {nom}')
    if e.get('a_eviter'): raise ValueError(f'son à éviter : {k} ({e["a_eviter"]})')
    f = D.f if f is None else f
    off = float(e.get('impact_s') or 0.0) * FPS if align else 0.0
    name = 'assets/sfx/' + e['fichier'] if k.startswith('voix/') else k     # 'voix/…' désigne les petites voix du pack
    ev = D.sfx(name, vol, at=at, pan=pan, rate=rate, delay=(f - D.f) - off, dur=dur, fi=fi, fo=fo, start=start)
    if coup: ev['coup'] = int(coup)
    if tag: ev['tag'] = tag
    return ev


def voix_de(perso):
    """fichiers de petite voix d'un perso (dans l'ordre d'alternance)"""
    vs = VOIX.get(perso) or voice_files(perso)
    for v in vs:
        if any(x in v for x in VOIX_INTERDITES): raise ValueError(f'{v} n\'est pas une petite voix ({perso})')
    return vs


# ------------------------------------------------------------------------------------------- scène, décor, persos
def scene(duree_s=None, images=None, vue='cour', lumiere='crepuscule', etalonnage=True):
    """-> (D, S) : Director de duree_s secondes (ou `images`), Stage, décor (vue de engine/decor_ecole.py, ou un dict D.bg),
    étalonnage crépuscule de l'essai, timeline vide. Tout l'état du kit est dans D.kit."""
    n = int(images or round(duree_s * FPS))
    D = Director(n)
    S = Stage(D)
    D.kit = dict(S=S, tl=dict(coupes=[], repliques=[], impacts=[], avertissements=[]), musique=None, triche={}, plan='large',
                 voix_i={}, voile=None, lumiere=lumiere)
    decor(D, vue, lumiere, etalonnage)
    return D, S


def decor(D, vue='cour', lumiere='crepuscule', etalonnage=True):
    """change de décor (au moment d'une coupe) : vue de decor_ecole ('cour', 'plongee', 'tour', 'facade') ou dict D.bg"""
    if isinstance(vue, str) and vue.startswith('r2:'):          # décor réaliste du film 2 : 'r2:<décor>[:<état>]' (engine/DECOR2.md)
        from . import decor2
        p = vue.split(':'); ok = decor2.info(p[1])['lumieres']
        decor2.pose(D, p[1], lumiere if lumiere in ok else None, p[2] if len(p) > 2 else 'normal', etalonnage=etalonnage)
        D.kit['vue'] = vue
        return
    D.bg = dict(vue) if isinstance(vue, dict) else de.bg(vue, lumiere)
    if etalonnage:
        D.bg['grade'] = dict(GRADE_BG)
        D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.65
    D.kit['vue'] = vue if isinstance(vue, str) else None


def acteur(D, cle, x=0.0, face=1, d=0.0, pose=None, contour=None):
    """ajoute un perso (clé de catalogue) immobile (image fixe : `pose` ou la 1re image de idle) ; contour chaud au crépuscule"""
    S = D.kit['S']
    a = S.add(cle, x=x, face=face)
    a.d = float(d)
    if pose: a.pose(pose)
    else: S.idle(a)
    if contour if contour is not None else D.kit['lumiere'] == 'crepuscule': S.rim(a, **RIM_CHAUD)
    return a


def maintenant(D, gen, cat='act'):
    """lance une tâche dont la 1re étape s'exécute À CETTE IMAGE (D.go démarre une image plus tard)"""
    t = D.go(gen, cat)
    try:
        v = next(gen); t.wait = max(0, int(v or 1) - 1)
    except StopIteration:
        t.alive = False
    return t


def impact(D, attaquant, cible, puissance=3, note=''):
    """note un coup dans la timeline à CETTE image (à appeler à l'image de contact ; ses sons : sfx(…, coup=puissance))"""
    D.kit['tl']['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant=getattr(attaquant, 'char', attaquant),
                                       cible=getattr(cible, 'char', cible), puissance=puissance, note=note))


def avertir(D, msg):
    print('  ! ' + msg); D.kit['tl']['avertissements'].append(msg)


# ------------------------------------------------------------------------------------------- répliques
# Tempo des dialogues. Demande de l'utilisateur : « rapide pour les combats, PAS rapide pour les dialogues ».
# Une scène l'active en tête de fichier :  kit.TEMPO_DIALOGUE = 1.3 ; kit.PAUSE_DIALOGUE = 15
#   TEMPO_DIALOGUE : multiplie le temps d'affichage automatique de chaque réplique ;
#   PAUSE_DIALOGUE : images de respiration ajoutées APRÈS chaque réplique dans ce que renvoie kit.replique
#                    (`yield kit.replique(…)` attend donc la fin de la réplique + ce petit temps ; le sous-titre, lui,
#                    disparaît à la fin de la réplique). 0 et 1.0 = comportement d'origine (scènes déjà rendues).
TEMPO_DIALOGUE = 1.0
PAUSE_DIALOGUE = 0


def duree_lecture(texte):
    """images d'affichage mesurées dans ses vidéos : 0,82 s + 0,041 s par caractère, au moins 1,3 s (× TEMPO_DIALOGUE)"""
    return max(int(round(39 * TEMPO_DIALOGUE)), int(round(FPS * (0.82 + 0.041 * len(texte)) * TEMPO_DIALOGUE)))


def _lum(hx):
    hx = hx.lstrip('#'); r, g, b = (int(hx[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _voile(D, perso, texte, pos, x, maxw, t0, dur, amt):
    """dégradé clair sur le DÉCOR seul (couche 'under') derrière le bloc du sous-titre"""
    name = ui.SUB.get(perso, (perso.capitalize(),))[0]
    lines, size, stroke, pitch, yc = ui.subtitle_layout(f'{name}: {texte}', pos, None, None, None, maxw)
    w = max(ui.text_w(l, ui.SUB_STYLE['font'], size) for l in lines) + 2 * stroke
    xc = W / 2 if x is None else x
    hb = size * 0.7 + (len(lines) - 1) * pitch + 2 * stroke
    x0, x1 = max(0.0, (xc - w / 2) / W - 0.01), min(1.0, (xc + w / 2) / W + 0.01)
    if pos == 'haut': y0, y1 = min(0.6, (yc + hb / 2 + 70) / H), 0.0
    else: y0, y1 = max(0.3, (yc - hb / 2 - 70) / H), min(1.0, (yc + hb / 2 + 20) / H)
    e = D.fx('shade', dur, 'under', delay=t0 - D.f, y0=y0, y1=y1, amt=amt, color=VOILE, x0=x0, x1=x1, soft=0.05)
    e['keep'] = True            # écran : traverse les coupes
    return e


def replique(D, perso, texte, acteur=None, pose=None, geste=None, fps=None, apres=None, pos=None, dur=None, voix=None,
             delay=0, x=None, maxw=None, voile='auto', vol=0.9, **kw):
    """réplique NON bloquante -> nombre d'images jusqu'à sa fin (`yield kit.replique(…)` attend la fin).
    Sous-titre « Nom: texte » (ui.subtitle : Montserrat Medium, couleur du perso, gros contour) qui REMPLACE la réplique
    précédente à l'image même ; petite voix du perso lancée à la même image (silence de tête sauté) ; durée auto
    (0,82 s + 0,041 s/caractère, min 1,3 s). pos : 'bas' (gros plans), 'haut' (plans de groupe), 'cri' (1 ligne) ; défaut
    selon le dernier cadrage du kit. Pendant la réplique, l'acteur (défaut : le perso du même nom) prend `pose` (image fixe)
    ou joue `geste` UNE fois ; à la fin il revient à l'image fixe d'avant (ou `apres`). voile='auto' : dégradé clair sur le
    décor sous un texte foncé à contour noir (Evan, Erzo, Ashura, Hanane, Sasaki) ; True / False / intensité 0..1."""
    S = D.kit['S']
    perso = perso.lower()
    if perso not in PERSOS: avertir(D, f'réplique : « {perso} » n\'est pas un nom du serveur')
    a = acteur if acteur is not None else S.cast.get(perso)
    d = int(dur or duree_lecture(texte))
    t0 = D.f + int(delay)
    plan = D.kit['plan']
    if pos is None: pos = 'haut' if plan in ('groupe', 'large') else 'bas'
    if plan in ('gros', 'champ') and x is None and pos != 'haut' and a is not None and a is D.kit.get('cadre'):
        sx = D.kit.get('sx_parle', 0.5)                                # gros plan / champ : le texte à l'écart du perso cadré
        x, maxw = (W * 0.69, maxw or 1060) if sx < 0.5 else (W * 0.31, maxw or 1060)
        pr = ui.SUB_PRESETS.get(pos, ui.SUB_PRESETS['bas'])
        nm = ui.SUB.get(perso, (perso.capitalize(),))[0]
        if not ui.split_lines(f'{nm}: {texte}', ui.SUB_STYLE['font'], int(pr['size'] * 0.92), maxw, pr.get('lines', 2), 2 * pr['stroke']):
            x, maxw = None, None                                       # trop long pour le bloc de côté : centré, pleine largeur
    for u in D.uis:                                                           # remplace la réplique précédente (toute place)
        if u['kind'] == 'subtitle' and u['t0'] < t0 and (u['dur'] is None or u['t0'] + u['dur'] > t0):
            u['dur'] = t0 - u['t0']
    ov = D.kit.get('voile')
    if ov is not None and ov['t0'] < t0 < ov['t0'] + ov['dur']: ov['dur'] = t0 - ov['t0']
    kw2 = dict(kw)
    if x is not None: kw2['x'] = x
    if maxw is not None: kw2['maxw'] = maxw
    S.sub(perso, texte, d, pos=pos, blip=False, delay=delay, **kw2)
    vs = voix_de(perso)
    if voix is None:
        i = D.kit['voix_i'].get(perso, 0); D.kit['voix_i'][perso] = i + 1
        voix = vs[i % len(vs)] if vs else None
    elif isinstance(voix, int): voix = vs[voix % len(vs)]
    if voix:
        if any(z in voix for z in VOIX_INTERDITES): raise ValueError(f'{voix} n\'est pas une petite voix')
        ev = D.sfx(voix, vol, delay=delay, start=voice_onset(voix))
        ev['voix'] = perso
        if pos == 'cri': ev['cri'] = True
    _, fill, stroke = ui.SUB.get(perso, ('', '#ffffff', '#000000'))
    amt = (0.5 if (_lum(stroke) < 0.3 and _lum(fill) < 0.5) else 0.0) if voile == 'auto' else (0.5 if voile is True else float(voile or 0))
    D.kit['voile'] = _voile(D, perso, texte, pos, kw2.get('x'), kw2.get('maxw'), t0, d, amt) if amt > 0 else None
    if a is not None and (pose or geste or apres):
        def g():
            if delay: yield delay
            prev = (a.gk, a.faces, a.air)
            if geste: a.play(geste, fps=fps, loop='once')
            elif pose: a.pose(pose)
            tok = a.frames
            yield d
            if a.frames is tok:                       # personne n'a changé sa pose entre-temps : retour à l'image fixe
                if apres: a.pose(apres)
                else: a.raw(prev[0], prev[1], prev[2])
        maintenant(D, g())
    D.kit['tl']['repliques'].append(dict(image=t0, temps_s=round(t0 / FPS, 3), perso=perso, texte=texte, voix=voix, duree_images=d,
                                         fin_image=t0 + d, position=pos, plan=plan, coupe=len(D.kit['tl']['coupes'])))
    return int(delay) + d + int(PAUSE_DIALOGUE)


# ------------------------------------------------------------------------------------------- cadrages de dialogue
def bbox(a):
    """boîte monde (x0, x1, y0, y1) de l'image affichée de a (échelle de la planche et sx/sy compris)"""
    fr = a.sh.frame(a.gk, a.faces, a.air)
    k = a.sh.scale
    xs = sorted([a.x + a.face * (0 - fr.ax) * k * a.sx, a.x + a.face * (fr.w - fr.ax) * k * a.sx])
    return xs[0], xs[1], a.y + (fr.ay - fr.h) * k * a.sy, a.y + fr.ay * k * a.sy


def hauteur_debout(a):
    """hauteur debout en unités monde (Evan 33, Darky 37)"""
    return float(a.sh.stand_h)


def _annule_triche(D):
    for a, (x, d) in D.kit['triche'].items(): a.x, a.d = x, d; a.px = a.x
    D.kit['triche'] = {}


def _coupe(D, plan, label, cx, cy, z, hc, duree, douce, pousse, roll=0.0):
    for e in D.fxs:                                   # les effets posés dans le monde au plan précédent s'arrêtent
        if e.get('keep'): continue
        if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
    for a in D.actors: a.trail_n = 0
    cam = D.cam
    cam.free(); cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=False)
    if douce: cam.to(duree or 120, 'lin', zmul=pousse)          # caméra douce : lente poussée, jamais un plan figé
    D.kit['plan'] = plan
    if plan not in ('gros', 'champ'): D.kit['cadre'] = None
    D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=plan, label=label or plan, z=round(z, 2)))
    return dict(cx=cx, cy=cy, z=z)


def _hauteur_ok(D, acts, z, plan):
    for a in acts:
        hp = hauteur_debout(a) * z
        if hp < 110: avertir(D, f'image {D.f} ({plan}) : {a.char} ne fait que {hp:.0f} px de haut (< 110)')


def _haut_tete(a):
    """haut de la tête (y monde) : hauteur debout, ou plus haut si l'image affichée dépasse (bras levés exceptés : on cadre la tête)"""
    return a.y + hauteur_debout(a)


def gros_plan(D, a, z=None, cote='auto', tete=0.11, taille=1.15, hc=None, duree=None, douce=True, pousse=1.03, label=None):
    """GROS PLAN sur a (visage + buste, perso ~1,15 hauteur d'écran par défaut, haut de la tête à `tete` du haut de l'image) ;
    perso au tiers gauche s'il regarde à droite (de l'air devant lui) ; cote = 'auto' | 0..1 (x écran). Sous-titres 'bas',
    posés automatiquement à l'écart du perso."""
    _annule_triche(D)
    h = hauteur_debout(a)
    z = z or taille * H / h
    sx = (0.36 if a.face > 0 else 0.64) if cote == 'auto' else float(cote)
    D.kit['sx_parle'] = sx; D.kit['cadre'] = a
    return _coupe(D, 'gros', label, a.x - (sx - 0.5) * W / z, _haut_tete(a) - (0.5 - tete) * H / z, z,
                  hc if hc is not None else a.y + h * 0.75, duree, douce, pousse)


def plan_a_deux(D, a, b, z=None, yeux=0.30, remplir=0.80, hc=None, duree=None, douce=True, pousse=1.025, label=None):
    """PLAN À DEUX : les deux persos remplissent l'image (zoom qui les fait tenir sur `remplir` de la largeur), yeux du plus
    grand au tiers haut, pieds vers le bas de l'image (les sous-titres 'bas' passent sur les jambes, comme chez lui)."""
    _annule_triche(D)
    bs = [bbox(a), bbox(b)]
    xl, xr = min(q[0] for q in bs), max(q[1] for q in bs)
    hmax = max(hauteur_debout(a), hauteur_debout(b))
    z = z or min(remplir * W / max(1.0, xr - xl), 0.95 * H / hmax)
    _hauteur_ok(D, (a, b), z, 'plan à deux')
    ey = hmax * 0.80
    return _coupe(D, 'deux', label, (xl + xr) / 2, ey - (0.5 - yeux) * H / z, z, hc if hc is not None else hmax * 0.7,
                  duree, douce, pousse)


def champ(D, parle, ecoute, z=None, taille=0.92, amorce=True, d_amorce=-30.0, tete=0.09, bord=0.72, duree=None, douce=True,
          pousse=1.025, label=None):
    """CHAMP sur `parle` (au tiers de l'image, haut de la tête à `tete`), par-dessus l'épaule de `ecoute` : amorce au premier
    plan (profondeur d_amorce : plus grande et floue), son bord intérieur à `bord` de la largeur. Contrechamp =
    champ(D, ecoute, parle) : la règle des 180° est tenue toute seule (celui de gauche dans le monde reste à gauche de
    l'écran). Les deux se regardent. Les sous-titres passent du côté de l'amorce. L'amorce est une « triche » de place
    (x, profondeur) annulée au cadrage suivant."""
    _annule_triche(D)
    parle.look(ecoute); ecoute.look(parle)
    h = hauteur_debout(parle)
    z = z or taille * H / h
    gauche = parle.x < ecoute.x                            # le perso qui parle est à gauche : il est au tiers gauche
    sx = 0.33 if gauche else 0.67
    D.kit['sx_parle'] = sx; D.kit['cadre'] = parle
    cx = parle.x - (sx - 0.5) * W / z
    cy = _haut_tete(parle) - (0.5 - tete) * H / z
    hc = parle.y + h * 0.78                                # horizon à hauteur des yeux : les regards se croisent
    if amorce:
        D.kit['triche'][ecoute] = (ecoute.x, ecoute.d)
        ecoute.d = d_amorce
        from .render import depth_cam
        c2, sig = depth_cam(Cam(cx, cy, z, 0.0, hc), d_amorce, dict(D.bg))
        x0, x1, _, _ = bbox(ecoute)
        wpx = (x1 - x0) * c2.z
        edge = W * (bord if gauche else 1 - bord)
        sx_c = edge + (wpx * 0.5 if gauche else -wpx * 0.5)
        ecoute.x = c2.cx + (sx_c - W / 2) / c2.z - ((x0 + x1) / 2 - ecoute.x)
        ecoute.px = ecoute.x
    return _coupe(D, 'champ', label, cx, cy, z, hc, duree, douce, pousse)


contrechamp = champ


def plan_groupe(D, *acts, z=None, marge=0.12, pieds=0.86, hc=30.0, duree=None, douce=True, pousse=1.02, label=None):
    """PLAN DE GROUPE : tous en pied, centrés, marges latérales `marge`, pieds à `pieds` de la hauteur, têtes sous la zone des
    sous-titres 'haut' ; garde-fou : chaque perso >= 110 px de haut."""
    _annule_triche(D)
    bs = [bbox(a) for a in acts]
    xl, xr = min(q[0] for q in bs), max(q[1] for q in bs)
    hmax = max(hauteur_debout(a) for a in acts)
    z = z or min((1 - 2 * marge) * W / max(1.0, xr - xl), (pieds - 0.27) * H / hmax)
    _hauteur_ok(D, acts, z, 'plan de groupe')
    return _coupe(D, 'groupe', label, (xl + xr) / 2, (pieds - 0.5) * H / z, z, hc, duree, douce, pousse)


def plan_large(D, cx, z=4.5, pieds=0.80, hc=30.0, duree=None, douce=True, pousse=1.02, label=None):
    """PLAN LARGE (décor) centré sur x monde cx ; sous-titres 'haut'"""
    _annule_triche(D)
    return _coupe(D, 'large', label, cx, (pieds - 0.5) * H / z, z, hc, duree, douce, pousse)


# ------------------------------------------------------------------------------------------- musique
def musique(D, fichier, debut_s=0.0, db=0.0, fondu_in=1.0, fondu_out=1.5, cles=None, credit=None):
    """musique de la scène : extrait continu du fichier à partir de debut_s ; db = niveau (avant la normalisation de sonie) ;
    fondus d'entrée / sortie (s) ; cles = [(image, dB), …] automatisation (interpolée en dB)."""
    p = fichier if os.path.isabs(fichier) else os.path.join(paths.ROOT, fichier)
    if not os.path.exists(p): raise FileNotFoundError(p)
    D.kit['musique'] = dict(fichier=os.path.relpath(p, paths.ROOT), debut_s=float(debut_s), db=float(db), fondu_in=float(fondu_in),
                            fondu_out=float(fondu_out), cles=list(cles or []), credit=credit)


def _musique_48k(rel):
    os.makedirs(os.path.join(WORK, 'musique'), exist_ok=True)
    wav = os.path.join(WORK, 'musique', os.path.splitext(os.path.basename(rel))[0] + '_48k.wav')
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(paths.ROOT, rel), '-ar', '48000', '-ac', '2',
                        '-c:a', 'pcm_f32le', wav], check=True)
    return wav


# ------------------------------------------------------------------------------------------- mixage (outils de l'essai)
SR = 48000
HIT_CATS = ('combat/coups', 'combat/parades', 'puissance/explosions')
HIT_TARGET = {2: -18.0, 3: -16.5, 4: -15.0}    # (retour utilisateur : les coups « pètent les oreilles » -> -3,5 à -4,5 dB)    # sonie 100 ms (LUFS) visée dans le mix final selon la puissance
VOICE_DB = -18.5             # crête RMS 50 ms des petites voix ; répliques criées + CRI_DB
CRI_DB = 2.0
VOICE_OVER_MUSIC = 8.0       # voix >= musique + 8 dB (300-3400 Hz)
VOICE_OVER_FX = 6.0          # voix >= bruitages + 6 dB (300-3400 Hz)
MUSIC_DUCK_VOICE = -7.0      # side-chain : la musique baisse sous les petites voix SEULEMENT
FX_DUCK_VOICE = -12.0        # bruitages hors coups baissés aussi sous les petites voix
HIT_COMP = dict(thr_db=-4.0, ratio=2.0, rel=0.008)   # pré-mixage des coups (seuil relatif au plafond) + écrêteur doux au plafond
FX_COMP = dict(thr_db=-17.0, ratio=4.0, rel=0.08, clip_db=-10.0)
FX_GAIN = 10 ** (-4.0 / 20)  # bruitages hors coups baissés de 4 dB : on entend plus la musique que les bruitages
A_MUS = 0.80
# ambiances de fond (oiseaux, vent, foule, pièce, ronron de machines) : JAMAIS sous une musique (soit l'une, soit l'autre)
AMB_LIT = ('ambiance/foule/', 'ambiance/interieur/', 'ambiance/matin/', 'ambiance/nuit/', 'ambiance/vent/', 'ambiance/soiree/',
           'ambiance/ville/', 'ambiance/portes/porte_grincement', 'tech/machines/ventilateur_ordinateur', 'tech/machines/serveur_nas_en_marche',
           'puissance/vent/vent_continu')
# bruitages qui grincent / font « ressort » : remplacés par de vrais sons d'énergie ou de métal qui claque
SUBST = (('tech/lasers/blaster_ressort_', 'puissance/feu/souffle_flamme_0', 5),
         ('tech/lasers/grand_ressort_tension_', 'puissance/electricite/arc_electrique_0', 4),
         ('tech/lasers/ressort_slinky_', 'puissance/electricite/arc_electrique_0', 4),
         ('puissance/metal/metal_tordu_', 'puissance/metal/metal_fracas_0', 9),
         ('puissance/metal/metal_crissement_', 'puissance/metal/metal_fracas_0', 9),
         ('puissance/charge/montee_puissance_04', 'puissance/charge/montee_puissance_07', 0),
         ('puissance/charge/montee_puissance_05', 'puissance/charge/montee_puissance_08', 0),
         ('puissance/charge/montee_puissance_06', 'puissance/charge/montee_puissance_09', 0))


def _substitue(e, rel):
    for a, b, k in SUBST:
        if rel.startswith(a):
            if k:
                i = int(''.join(c for c in rel[len(a):] if c.isdigit())[:2] or 1)
                nom = b + str((i - 1) % k + 1)
            else:
                nom = b
            e['name'] = nom          # en place : les crédits citent le son vraiment entendu
    return e


def _kweight(x):
    from scipy.signal import lfilter
    K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
    K2 = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])
    return lfilter(*K2, lfilter(*K1, x, axis=0), axis=0)


def _loud_series(xk, win_s, hop_s=0.01):
    ms = (xk.astype(np.float64) ** 2).sum(1) if xk.ndim == 2 else xk.astype(np.float64) ** 2
    c = np.concatenate([[0.0], np.cumsum(ms)])
    w = int(win_s * SR); h = int(hop_s * SR)
    st = np.arange(0, max(1, len(ms) - w + 1), h)
    return (st + w / 2) / SR, -0.691 + 10 * np.log10(np.maximum((c[st + w] - c[st]) / w, 1e-12))


def _win_max(ts, vals, t0, t1):
    k = (ts >= t0) & (ts <= t1)
    return float(vals[k].max()) if k.any() else -120.0


def _rms50_db(x, a=0, b=None):
    seg = x[a:b]
    seg = (seg ** 2).mean(1) if seg.ndim == 2 else seg ** 2
    w = int(0.05 * SR)
    if len(seg) < w: return -120.0
    c = np.convolve(seg, np.ones(w, np.float32) / w, mode='valid')
    return 10 * math.log10(max(float(c.max()), 1e-12))


def _smooth(g, k):
    if k <= 1: return g.astype(np.float32)
    gp = np.pad(g, (k, k), mode='edge')
    return np.convolve(gp, np.ones(k) / k, mode='same')[k:-k].astype(np.float32)


def _peak_gain(pk, thr, ratio, rel, look=0.002, dec=16):
    """compresseur / limiteur de crête à anticipation (ratio=inf : limiteur)"""
    from scipy.ndimage import maximum_filter1d
    L = max(1, int(look * SR))
    pm = maximum_filter1d(pk, size=2 * L + 1, mode='nearest')
    over = np.maximum(pm / thr, 1.0)
    need = over ** (-(1.0 - 1.0 / ratio)) if np.isfinite(ratio) else 1.0 / over
    m = len(need) // dec * dec
    nd = np.concatenate([need[:m].reshape(-1, dec).min(1), [need[m:].min()] if m < len(need) else []])
    gd = np.empty_like(nd); a = 1.0
    rr = math.exp(-dec / (rel * SR))
    for i, v in enumerate(nd):
        a = 1 - (1 - a) * rr
        if v < a: a = v
        gd[i] = a
    return _smooth(np.repeat(gd, dec)[:len(need)], max(1, L // 2))


def _true_peak_env(y, os_=4, pad=256):
    from scipy.signal import resample_poly
    n = len(y)
    yp = np.vstack([np.zeros((pad, 2), y.dtype), y, np.zeros((pad, 2), y.dtype)])
    up = np.abs(resample_poly(yp, os_, 1, axis=0)).max(1)[pad * os_:(pad + n) * os_]
    if len(up) < n * os_: up = np.concatenate([up, np.zeros(n * os_ - len(up))])
    return np.maximum(up.reshape(n, os_).max(1), np.abs(y).max(1))


def _soft_clip(x, c, knee=0.7):
    a = np.abs(x); t = knee * c
    y = x.copy(); o = a > t
    y[o] = np.sign(x[o]) * (t + (c - t) * np.tanh((a[o] - t) / (c - t)))
    return y


def _shape(n, pts):
    s = np.zeros(n, np.float32)
    a, b = max(0, int(pts[0][0])), min(n, int(pts[-1][0]) + 1)
    if b > a: s[a:b] = np.interp(np.arange(a, b), [float(p[0]) for p in pts], [float(p[1]) for p in pts])
    return s


def _render_event(e, n, hp=None):
    """un évènement audio -> (premier échantillon, bloc stéréo) ; même lecture que engine/audio (panoramique, extrait, fondus)"""
    from . import audio
    from scipy.signal import sosfiltfilt
    p = audio.resolve(e['name'])
    if p is None:
        print('  [son introuvable]', e['name']); return None
    x = audio.load(p, e.get('rate', 1.0))
    st = int(e.get('start', 0.0) * SR)
    if st: x = x[st:]
    if 'dur' in e: x = x[:int(e['dur'] * SR)]
    x = x.copy(); m = len(x)
    if m == 0: return None
    fi = int(e.get('fi', 0.0) * SR); fo = int(e.get('fo', 0.0) * SR)
    if fi > 0: x[:min(fi, m)] *= np.linspace(0, 1, min(fi, m), dtype=np.float32)[:, None]
    if fo > 0: x[max(0, m - fo):] *= np.linspace(1, 0, min(fo, m), dtype=np.float32)[:, None]
    elif m > 400: x[-400:] *= np.linspace(1, 0, 400, dtype=np.float32)[:, None]
    th = (e.get('pan', 0.0) + 1) * math.pi / 4; v = e.get('vol', 1.0)
    gl, gr = math.cos(th) * 1.414 * v, math.sin(th) * 1.414 * v
    s0 = int(round(e['f'] / float(FPS) * SR))
    if s0 >= n or s0 < 0: return None
    m = min(m, n - s0)
    mono = x[:m].mean(1)
    out = np.empty((m, 2), np.float32)
    out[:, 0] = mono * gl * 0.5 + x[:m, 0] * gl * 0.5
    out[:, 1] = mono * gr * 0.5 + x[:m, 1] * gr * 0.5
    if hp is not None and m > 30: out = sosfiltfilt(hp, out, axis=0).astype(np.float32)
    audio.USED.add(os.path.relpath(p, paths.ROOT))
    return s0, out


def _bus(events, n, hp=None):
    b = np.zeros((n, 2), np.float32)
    for e in events:
        r = _render_event(e, n, hp)
        if r is not None: b[r[0]:r[0] + len(r[1])] += r[1]
    return b


def _voice_span(x):
    v = np.abs(x).max(1).astype(np.float64)
    w5 = int(0.005 * SR)
    e = np.convolve(v ** 2, np.ones(w5) / w5, 'same')
    pk = float(e.max())
    if pk <= 0: return 0, len(v)
    on = int(np.argmax(e > pk * 10 ** (-2.5)))
    end = int(np.nonzero(e > pk * 1e-3)[0].max())
    return on, max(end, on + w5)


def _is_voice(e):
    return bool(e.get('voix')) or e['name'].startswith('voix/')


def mix_audio(D, out_wav, lufs=-15.0, ceil_db=-2.0, verbose=True):
    """Mixage générique (recette de l'essai, sans ses réglages propres) -> rapport (dict, aussi dans D.kit['mixage']).
      bus : petites voix (une par réplique), coups (sons coup=… ou des catégories combat/coups, combat/parades,
      puissance/explosions ; regroupés par image), autres bruitages, musique (D.kit['musique']).
      1. coups pré-mixés (compresseur 2:1 dès -4 dB sous le plafond, relâchement 8 ms, écrêteur doux au plafond) et mis chacun à
         sa sonie 100 ms visée (p2 -14,5 / p3 -12,5 / p4 -10,5 LUFS) : ils ressortent sans que le limiteur les écrase ;
      2. musique : extrait continu, passe-haut 35 Hz, fondus, automatisation ; baissée de 12 dB sous les petites voix SEULEMENT
         (60 ms avant l'attaque réelle -> 250 ms après la fin) ; bruitages hors coups baissés de 10 dB sous les voix ;
      3. voix : crête RMS 50 ms à -18,5 dB (criées +2), et >= musique + 8 dB, >= bruitages + 6 dB dans 300-3400 Hz ;
      4. sonie intégrée -> lufs, limiteur de crête RÉELLE (x4) au plafond ceil_db ; fondus au noir de run() appliqués au son."""
    import soundfile as sf
    import pyloudnorm as pyln
    from scipy.signal import butter, sosfiltfilt
    from . import audio
    N = D.N; n = int(round(N / FPS * SR))
    cat = catalogue_sons()
    ev = list(D.audio)
    voices = [e for e in ev if _is_voice(e)]
    hits_ev, fx_ev, amb_ev = [], [], []
    for e in ev:
        if _is_voice(e): continue
        p = audio.resolve(e['name'])
        rel = os.path.relpath(p, paths.SFX) if p else ''
        e = _substitue(e, rel)
        if rel.startswith(AMB_LIT): amb_ev.append(e); continue
        (hits_ev if (e.get('coup') or rel.startswith(HIT_CATS)) else fx_ev).append(e)
    groups = []                                            # coups regroupés : transitoire à moins de 3 images
    for e in sorted(hits_ev, key=lambda e: e['f']):
        k, ce = _cle_son(audio.resolve(e['name']) or e['name'])
        fx_ = e['f'] + float((ce or {}).get('impact_s') or 0.0) * FPS
        if groups and fx_ - groups[-1]['f'] <= 3: groups[-1]['evs'].append(e); groups[-1]['p'] = max(groups[-1]['p'], e.get('coup') or 3)
        else: groups.append(dict(f=fx_, p=int(e.get('coup') or 3), evs=[e]))
    hp = butter(4, 40, 'high', fs=SR, output='sos')
    bp_v = butter(4, [300, 3400], 'band', fs=SR, output='sos')
    bus_fx = _bus(fx_ev, n, hp) * FX_GAIN
    bus_amb = _bus(amb_ev, n, hp) * FX_GAIN
    bus_h = [_bus(g['evs'], n, hp) for g in groups]
    vinfo = []
    for e in voices:
        b_ = _bus([e], n)
        s0 = int(round(e['f'] / FPS * SR))
        on, end = _voice_span(b_[s0:min(n, s0 + 3 * SR)]) if s0 < n else (0, 1)
        vinfo.append(dict(ev=e, bus=b_, a=s0 + on, b=s0 + end, cri=bool(e.get('cri')), adj=1.0, perso=e.get('voix', '?')))
    duck_m_db = np.zeros(n, np.float32); duck_fx_db = np.zeros(n, np.float32)
    for v in vinfo:
        t1 = v['a'] - int(0.06 * SR); t0 = t1 - int(0.04 * SR); t2 = v['b'] + int(0.25 * SR); t3 = t2 + int(0.06 * SR)
        shp = _shape(n, [(t0, 0), (t1, 1), (t2, 1), (t3, 0)])
        duck_m_db = np.minimum(duck_m_db, MUSIC_DUCK_VOICE * shp); duck_fx_db = np.minimum(duck_fx_db, FX_DUCK_VOICE * shp)
    duck_m = (10 ** (duck_m_db / 20.0)).astype(np.float32)
    duck_fx = (10 ** (duck_fx_db / 20.0)).astype(np.float32)
    T = np.arange(n) / SR * FPS
    mus = np.zeros((n, 2), np.float32)
    ms = D.kit.get('musique')
    if ms:
        x, _ = sf.read(_musique_48k(ms['fichier']), dtype='float32', always_2d=True)
        s0 = int(round(ms['debut_s'] * SR))
        if s0 < 0:                                   # debut_s < 0 : la musique commence -debut_s secondes après l'image 0
            x = np.vstack([np.zeros((-s0, x.shape[1]), np.float32), x]); s0 = 0
        seg = x[s0:s0 + n]
        if len(seg) < n:
            avertir(D, f'musique trop courte : {len(seg) / SR:.1f} s pour {n / SR:.1f} s de scène')
            seg = np.vstack([seg, np.zeros((n - len(seg), 2), np.float32)])
        mus = sosfiltfilt(butter(2, 35, 'high', fs=SR, output='sos'), seg, axis=0).astype(np.float32)
        keys = ms['cles'] or [(0, 0.0), (N, 0.0)]
        g = 10 ** ((np.interp(T, [k[0] for k in keys], [k[1] for k in keys]) + ms['db']) / 20.0)
        fi_, fo_ = ms['fondu_in'] * SR, ms['fondu_out'] * SR
        i_ = np.arange(n)
        if fi_ > 0: g = g * np.clip(i_ / fi_, 0, 1)
        if fo_ > 0: g = g * np.clip((n - i_) / fo_, 0, 1)
        mus = mus * (A_MUS * g).astype(np.float32)[:, None]
        # soit ambiance, soit musique : l'ambiance s'efface (fondu 0,5 s) partout où la musique s'entend
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        on = maximum_filter1d((g > 10 ** (-30 / 20)).astype(np.float32), int(1.0 * SR))
        lis = uniform_filter1d(on, int(0.5 * SR))
        bus_amb = bus_amb * (1.0 - np.clip(lis, 0, 1))[:, None]
    bus_fx = bus_fx + bus_amb
    master = np.ones(n, np.float32)                       # fondus au noir de run() (image et son ensemble)
    fn_in, fn_out = D.kit.get('fondu', (0, 0))
    if fn_in: master *= np.clip(T / fn_in, 0, 1).astype(np.float32)
    if fn_out: master *= np.clip((N - T) / fn_out, 0, 1).astype(np.float32)
    meter = pyln.Meter(SR)
    ceil = 10 ** (ceil_db / 20.0)
    thr_h = ceil * 10 ** (HIT_COMP['thr_db'] / 20.0)
    G, gv = 1.0, 1.0
    gi = [1.0] * len(groups)

    def assemble():
        Hraw = (sum(gi[j] * bus_h[j] for j in range(len(groups))) * G) if groups else np.zeros((n, 2), np.float32)
        gh = _peak_gain(np.abs(Hraw).max(1), thr_h, HIT_COMP['ratio'], HIT_COMP['rel'], look=0.001)
        Hc = _soft_clip(Hraw * gh[:, None], ceil)
        music = G * mus * duck_m[:, None]
        fxr = G * bus_fx * duck_fx[:, None]
        gf = _peak_gain(np.abs(fxr).max(1), ceil * 10 ** (FX_COMP['thr_db'] / 20.0), FX_COMP['ratio'], FX_COMP['rel'], look=0.001)
        fxo = _soft_clip(fxr * gf[:, None], ceil * 10 ** (FX_COMP['clip_db'] / 20.0))
        V = np.zeros((n, 2), np.float32)
        for v in vinfo: V += v['bus'] * (G * gv * v['adj'] * (10 ** (CRI_DB / 20) if v['cri'] else 1.0))
        pre = (music + fxo + Hc + V) * master[:, None]
        gl = _peak_gain(_true_peak_env(pre), ceil, np.inf, 0.15, look=0.005, dec=32)
        return dict(out=(pre * gl[:, None]).astype(np.float32), H=Hc, music=music, fxo=fxo, V=V, gl=gl)

    hist = []
    for it in range(12):
        r = assemble(); out = r['out']
        Li = meter.integrated_loudness(out.astype(np.float64))
        if not np.isfinite(Li): break
        G *= 10 ** ((lufs - Li) / 20.0)
        ts, L100 = _loud_series(_kweight(out), 0.1)
        err = []
        for j, g_ in enumerate(groups):
            Lh = _win_max(ts, L100, (g_['f'] - 0.5) / FPS, (g_['f'] + 8) / FPS)
            e_ = HIT_TARGET.get(g_['p'], -12.5) - Lh
            red = -20 * math.log10(max(float(r['gl'][int(g_['f'] / FPS * SR):int((g_['f'] + 8) / FPS * SR)].min(initial=1.0)), 1e-6))
            step = 0.7 * e_ if (red < 2.0 or e_ < 0) else 0.0             # le limiteur rabote déjà : on ne pousse plus
            gi[j] = float(np.clip(gi[j] * 10 ** (step / 20.0), 0.05, 12.0)); err.append(abs(e_) if step else 0.0)
        lv = []
        fxb = sosfiltfilt(bp_v, r['fxo'] + r['H'], axis=0); mub = sosfiltfilt(bp_v, r['music'], axis=0)
        for v in vinfo:
            vb = v['bus'] * (G * gv * v['adj'] * (10 ** (CRI_DB / 20) if v['cri'] else 1.0))
            if not v['cri']: lv.append(_rms50_db(vb, v['a'], v['b']) - 20 * math.log10(v['adj']))
            l_vb = _rms50_db(sosfiltfilt(bp_v, vb[v['a']:v['b']], axis=0))
            need = max(0.0, VOICE_OVER_MUSIC + 0.5 - (l_vb - _rms50_db(mub, v['a'], v['b'])),
                       VOICE_OVER_FX + 0.5 - (l_vb - _rms50_db(fxb, v['a'], v['b'])))
            v['adj'] = float(min(v['adj'] * 10 ** (need / 20.0), 10 ** (6.0 / 20.0)))
        if lv: gv *= 10 ** ((VOICE_DB - float(np.median(lv))) / 20.0)
        hist.append(dict(it=it, sonie=round(Li, 2), erreur_coups=round(max(err or [0]), 2)))
        if abs(lufs - Li) < 0.05 and max(err or [0]) < 0.4 and it >= 3: break
    r = assemble(); out = r['out']
    Li = meter.integrated_loudness(out.astype(np.float64))
    if np.isfinite(Li): out = out * 10 ** ((lufs - Li) / 20.0)
    out = np.clip(out, -ceil, ceil)
    os.makedirs(os.path.dirname(out_wav), exist_ok=True)
    sf.write(out_wav, out, SR, subtype='PCM_24')
    ts, L100 = _loud_series(_kweight(out), 0.1)
    mub = sosfiltfilt(bp_v, r['music'], axis=0)
    rep = dict(sonie_wav=round(float(meter.integrated_loudness(out.astype(np.float64))), 2), plafond_dbfs=ceil_db, iterations=hist,
               coups=[dict(image=round(g_['f'], 1), puissance=g_['p'], sonie_100ms=round(_win_max(ts, L100, (g_['f'] - 0.5) / FPS,
                           (g_['f'] + 8) / FPS), 1), visee=HIT_TARGET.get(g_['p'])) for g_ in groups],
               voix=[dict(perso=v['perso'], fichier=v['ev']['name'], image_sous_titre=round(v['ev']['f'], 2),
                          attaque_reelle_image=round(v['a'] / SR * FPS, 2), decalage_images=round(v['a'] / SR * FPS - v['ev']['f'], 2),
                          crete_rms50_db=round(_rms50_db(out, v['a'], v['b']), 1),
                          au_dessus_musique_db=(round(_rms50_db(sosfiltfilt(bp_v, out[v['a']:v['b']], axis=0)) - _rms50_db(mub, v['a'], v['b']), 1)
                                                if ms else None)) for v in vinfo])
    D.kit['mixage'] = rep
    if verbose:
        print(f"  mix : {rep['sonie_wav']} LUFS (wav), {len(groups)} coups, {len(vinfo)} petites voix ->", os.path.relpath(out_wav, paths.ROOT))
    return rep


def mesure(path):
    """ffmpeg ebur128 sur le fichier final (après AAC) -> (sonie intégrée LUFS, crête réelle dBTP, LRA)"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    I = TP = LRA = None
    for line in r.stderr.splitlines()[::-1]:
        s = line.strip()
        if s.startswith('I:') and I is None: I = float(s.split()[1])
        if s.startswith('Peak:') and TP is None: TP = float(s.split()[1])
        if s.startswith('LRA:') and LRA is None: LRA = float(s.split()[1])
    return I, TP, LRA


def multiplexe(video, wav, out):
    tmp = out + '.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)


def mix_et_multiplexe(D, video, wav, final, lufs=-15.0, ceil=-2.0):
    """mixe, multiplexe (vidéo copiée, AAC 256 kb/s), MESURE le fichier final et corrige jusqu'à -15 ±0,3 LUFS et une crête
    réelle <= -1,1 dBTP APRÈS l'AAC (l'AAC ajoute ~0,7 dB de crête : plafond de départ -2 dBFS)"""
    target = lufs
    mix_audio(D, wav, lufs=lufs, ceil_db=ceil)
    I = TP = LRA = None
    for it in range(5):
        multiplexe(video, wav, final)
        I, TP, LRA = mesure(final)
        print(f'  après AAC : {I} LUFS, crête réelle {TP} dBTP (cible {target} ±0,5 ; crête < -1)')
        if I is None or TP is None: break
        ok_i = abs(I - target) <= 0.3; ok_tp = TP <= -1.1
        if ok_i and ok_tp: break
        if not ok_i: lufs += (target - I)
        if not ok_tp: ceil -= (TP + 1.2)
        mix_audio(D, wav, lufs=lufs, ceil_db=ceil, verbose=False)
    D.kit['mesure_son'] = dict(lufs_integre=I, crete_reelle_dbtp=TP, lra_lu=LRA, plafond_dbfs=round(ceil, 2),
                               ok=bool(I is not None and abs(I - target) <= 0.5 and TP < -1.0),
                               mesure='ffmpeg ebur128 (peak=true) sur le .mp4 final, après encodage AAC 256 kb/s')
    return I, TP


# ------------------------------------------------------------------------------------------- timeline, crédits
def export_timeline(D, path):
    """timeline JSON : film, coupes (plans), répliques (image, voix), impacts, sons (fichiers, images), musique, mixage, mesures"""
    from . import audio
    tl = dict(D.kit['tl'])
    tl['sons'] = []
    for e in sorted(D.audio, key=lambda e: e['f']):
        p = audio.resolve(e['name'])
        tl['sons'].append(dict(image=round(e['f'], 2), temps_s=round(e['f'] / FPS, 3), fichier=os.path.relpath(p, paths.ROOT) if p else None,
                               volume=e['vol'], pan=round(e['pan'], 2), debut_dans_le_fichier_s=round(e.get('start', 0.0), 3),
                               duree_s=e.get('dur'), coup=e.get('coup'), petite_voix=e.get('voix')))
    tl['musique'] = D.kit.get('musique')
    tl['mixage'] = D.kit.get('mixage'); tl['mesure_son'] = D.kit.get('mesure_son')
    nc = len([c for c in tl['coupes'] if c['image'] > 0])
    tl['film'] = dict(images=D.N, fps=FPS, duree_s=round(D.N / FPS, 3), resolution=f'{W}x{H}', coupes=nc, plans=nc + 1,
                      fondu_au_noir_images=D.kit.get('fondu', (0, 0)))
    tl['avertissements'] = list(tl['avertissements']) + [w for w in D.warnings if w not in tl['avertissements']]
    json.dump(tl, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('  timeline ->', os.path.relpath(path, paths.ROOT))


LICENCES = {'CC-BY 3.0': 'https://creativecommons.org/licenses/by/3.0/', 'CC-BY 4.0': 'https://creativecommons.org/licenses/by/4.0/'}


def _credit_musique(rel):
    try:
        d = json.load(open(os.path.join(paths.ROOT, 'assets', 'music', 'libres', 'catalog.json'), encoding='utf-8'))
        for a in d.get('ambiances', []):
            for c in a.get('candidats', []):
                if c.get('fichier') == rel: return c
    except Exception:
        pass
    return None


def ecrire_credits(D, path, titre=''):
    """crédits automatiques : musique (catalogue des musiques libres), petites voix, bruitages (auteur, licence, source), sprites
    (planche de chaque perso), polices, décor"""
    from . import audio
    used = sorted({os.path.relpath(audio.resolve(e['name']), paths.ROOT) for e in D.audio if audio.resolve(e['name'])})
    cat = catalogue_sons()
    L = [f'LE GRAND RAID — {titre} — crédits', '']
    ms = D.kit.get('musique')
    if ms:
        c = _credit_musique(ms['fichier'])
        L.append('MUSIQUE')
        if c:
            L += [f"  « {c['titre']} » — {c['auteur']} ({c.get('site', '')})", f"    Licence : {c['licence']} — {c.get('licence_url', '')}",
                  f"    Page : {c.get('url', '')}", f"    Crédit : {c.get('credit', '')}"]
            if 'Soundimage' in c['licence']: L.append('    ATTENTION : licence Soundimage = crédit obligatoire DANS la vidéo (carton de fin).')
        else:
            L.append(f"  {ms['fichier']} — {ms.get('credit') or 'voir assets/music/CREDITS-MUSIQUES.txt'}")
        L += [f"    Passage utilisé : {ms['debut_s']:.2f} s -> {ms['debut_s'] + D.N / FPS:.2f} s (extrait, fondus, volume automatisé, "
              'baissé sous les petites voix, passe-haut 35 Hz).', '']
    L.append("PETITES VOIX (enregistrements des vidéos du serveur, pack de l'utilisateur)")
    L += ['  ' + u for u in used if u.startswith('pack/references/son/petites_voix')]
    L += ['', 'BRUITAGES ET VOIX (vrais enregistrements libres de droits, d\'après les catalog.json de assets/sfx)']
    for u in used:
        if not u.startswith('assets/sfx/'): continue
        e = cat.get(os.path.splitext(os.path.relpath(u, 'assets/sfx'))[0], {})
        lic = e.get('licence', '?')
        L += [f'  {os.path.relpath(u, "assets/sfx")}', f'    auteur : {e.get("auteur", "?")} — pack : {e.get("pack", "?")}',
              f'    licence : {lic} — source : {e.get("source", "?")}']
        if lic in LICENCES: L.append(f'    texte de la licence : {LICENCES[lic]} — modifications : extrait, fondus, niveau, filtrage, compression au mixage')
    L += ['', 'SPRITES (noms du serveur seulement : jamais les noms des persos d\'origine)']
    for k in sorted({a.char for a in D.actors}):
        try:
            c = json.load(open(os.path.join(paths.ROOT, 'catalogue', k + '.json'), encoding='utf-8'))
            rip = c.get('style', '').split('ripé par')[1].strip() if 'ripé par' in c.get('style', '') else ''
            L.append(f"  {c.get('perso', k)} : planche du pack de l'utilisateur (catalogue/{k}.json)" + (f' — sprites ripés par {rip}' if rip else ''))
        except Exception:
            L.append(f'  {k} : assets/sprites/{k}')
    L += ['', 'POLICES : Montserrat (Julieta Ulanovsky et al.), SIL Open Font License 1.1 — assets/fonts/CREDITS-POLICES.txt']
    if str(D.frames[0]['bg'].get('variant', '')).startswith('ecole.') if D.frames else False:
        L.append("DÉCOR : « la cour de l'école en papier », peint par le moteur (engine/decor_ecole.py).")
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('  crédits ->', os.path.relpath(path, paths.ROOT), f'({len(used)} fichiers son)')


# ------------------------------------------------------------------------------------------- construction + rendu
def fondu_noir(D, debut=0, fin=0):
    """fondus au noir courts (images) en début / fin de scène, image ET son (pour l'assemblage) ; après D.run()"""
    D.kit['fondu'] = (int(debut), int(fin))
    N = len(D.frames)
    for i, fr in enumerate(D.frames):
        a = 0.0
        if debut and i < debut: a = max(a, 1.0 - (i + 0.5) / debut)
        if fin and i >= N - fin: a = max(a, (i - (N - fin) + 0.5) / fin)
        if a > 0:
            fr['post'] = dict(fr['post']); fr['post']['fade'] = ('#000000', min(1.0, a))


def images_controle(D):
    """une image au milieu de chaque plan + la 12e image de chaque réplique"""
    cs = sorted({c['image'] for c in D.kit['tl']['coupes']} | {0}) + [D.N]
    fs = {(a + b) // 2 for a, b in zip(cs, cs[1:]) if b > a}
    fs |= {min(D.N - 1, r['image'] + 12) for r in D.kit['tl']['repliques']}
    return sorted(fs)


def run(build_fn, nom, workers=1, fondu=(0, 0), titre=None, argv=None):
    """construit (build_fn() -> D), mixe et rend vers out/film/<nom>.mp4 + <nom>_timeline.json + <nom>_credits.txt.
    argv (défaut sys.argv[1:]) : [] tout | ['build'] | ['mix'] | ['png', f1, f2…] (sans f : images_controle). Rendu :
    render_all avec force=True et `workers` processus (1 par défaut : 4 cœurs partagés). fondu = (images, images) au noir."""
    from . import render_all, rtool, render
    import cv2
    argv = sys.argv[1:] if argv is None else argv
    what = argv[0] if argv else 'all'
    os.makedirs(OUT_FILM, exist_ok=True)
    base = os.path.join(OUT_FILM, nom)
    D = build_fn()
    if fondu and any(fondu): fondu_noir(D, *fondu)
    pk = base + '.pk'
    D.save(pk)
    tl = D.kit['tl']
    print(f"{nom} : {D.N} images ({D.N / FPS:.1f} s), {len(tl['coupes'])} coupes, {len(tl['repliques'])} répliques, "
          f"{len(D.audio)} sons, {len(tl['avertissements']) + len(D.warnings)} avertissements")
    for w in tl['avertissements'] + list(D.warnings): print('  !', w)
    if what == 'png':
        od = base + '_controle'; os.makedirs(od, exist_ok=True)
        fs = [int(v) for v in argv[1:]] or images_controle(D)
        for f in fs:
            cv2.imwrite(os.path.join(od, f'f{f:04d}.png'), render.render_frame(D.frames[f]))
        rtool.sheet(D.frames, fs, base + '_planche.jpg', cols=4, tw=480, th=270)
        print('  images ->', os.path.relpath(od, paths.ROOT), '| planche ->', os.path.relpath(base + '_planche.jpg', paths.ROOT))
        return D
    wav = base + '_mix.wav'
    if what == 'remix':   # nouveau son (ex. nouvelles petites voix) sur la vidéo déjà rendue, sans refaire les images
        video = base + '_video.mp4'
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                                'stream=nb_read_packets', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip() or 0)
        if n != D.N: raise SystemExit(f'{nom} : la vidéo rendue a {n} images, la scène {D.N} : rendu complet nécessaire')
        mix_et_multiplexe(D, video, wav, base + '.mp4')
        export_timeline(D, base + '_timeline.json'); ecrire_credits(D, base + '_credits.txt', titre or nom)
        print('-> remixé :', os.path.relpath(base + '.mp4', paths.ROOT))
        return D
    if what == 'mix': mix_audio(D, wav)
    if what in ('build', 'mix'):
        export_timeline(D, base + '_timeline.json'); ecrire_credits(D, base + '_credits.txt', titre or nom)
        return D
    video = base + '_video.mp4'
    render_all.render_film(pk, video, workers=workers, chunk=150, crf=19, force=True)
    mix_et_multiplexe(D, video, wav, base + '.mp4')
    export_timeline(D, base + '_timeline.json'); ecrire_credits(D, base + '_credits.txt', titre or nom)
    fs = images_controle(D)
    rtool.sheet(D.frames, fs, base + '_planche.jpg', cols=4, tw=480, th=270)
    print('->', os.path.relpath(base + '.mp4', paths.ROOT), '| planche ->', os.path.relpath(base + '_planche.jpg', paths.ROOT))
    return D
