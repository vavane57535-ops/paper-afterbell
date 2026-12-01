"""Adaptateur catalogue -> moteur.

Charge, pour un perso <clé> :
  - assets/sprites/<clé>/sheet_rgba.png   planche détourée (fond transparent)
  - assets/sprites/<clé>/boxes.json       boîtes des images, ids « r<ligne>_<k> »
  - catalogue/<clé>.json                  catalogue vérifié (format dans CLAUDE.md) — FACULTATIF

et fournit ce dont le moteur a besoin : la liste d'images d'une animation, le sens sur la planche, l'ancre,
l'image d'impact, la boucle, les fps conseillés, les poses fixes.

Tant qu'un catalogue n'existe pas (ou pour une image qu'il ne nomme pas), on adresse directement les ids
de boxes.json :  'r13_21'  ·  ['r13_18', 'r13_19']  ·  'r13_18-22' (plage de la même ligne)  ·  'r13_18..r13_22'.
Une scène peut aussi déclarer ses propres animations avec Catalog.define(...).

Ce module ne modifie JAMAIS les fichiers catalogue/*.json (d'autres agents les écrivent).
"""
import json, os, re, warnings
import numpy as np
from PIL import Image
from . import paths

# sens par défaut quand il n'y a pas de catalogue (vu sur les planches-contact ; à confirmer par le catalogue)
DEFAUT_REGARDE = {'metallix': 'D'}
# boucle du catalogue -> mode de lecture du moteur
BOUCLE = {'propre': 'loop', 'cassee': 'once', 'cassée': 'once', 'non': 'once',
          'loop': 'loop', 'once': 'once', 'pingpong': 'pingpong'}
_ID = re.compile(r'^r(\d+)_(\d+)$')
_RANGE1 = re.compile(r'^r(\d+)_(\d+)-(\d+)$')
_RANGE2 = re.compile(r'^r(\d+)_(\d+)\.\.r(\d+)_(\d+)$')


def faces_of(regarde, default='L'):
    """'G'/'D' (catalogue) ou 'L'/'R' (moteur) -> 'L'/'R'"""
    if regarde is None: return default
    r = str(regarde).upper()[:1]
    return {'G': 'L', 'L': 'L', 'D': 'R', 'R': 'R'}.get(r, default)


class Catalog:
    def __init__(self, key, sprites_dir=None, catalogue_path=None):
        self.key = key
        self.dir = sprites_dir or os.path.join(paths.SPRITES, key)
        bj = json.load(open(os.path.join(self.dir, 'boxes.json')))
        boxes = bj['boxes'] if isinstance(bj, dict) else bj
        self.boxes = {b['id']: b for b in boxes}
        self.rows = {}
        self.alias = {}                      # fragments fusionnés par le découpage (« merged ») -> id qui les contient
        for b in boxes:
            self.rows.setdefault(int(b['row']), []).append(b['id'])
            for m in b.get('merged', []) or []: self.alias[m] = b['id']
        for r in self.rows.values():
            r.sort(key=lambda i: self.boxes[i]['k'])
        self.img = np.asarray(Image.open(os.path.join(self.dir, 'sheet_rgba.png')).convert('RGBA')).copy()
        cp = catalogue_path or os.path.join(paths.CATALOGUE, key + '.json')
        self.path = cp
        self.data = None
        if os.path.exists(cp):
            try:
                self.data = json.load(open(cp, encoding='utf-8'))
            except Exception as ex:          # catalogue en cours d'écriture par un autre agent : on continue sans
                warnings.warn(f'catalogue {cp} illisible ({ex}) : ids bruts seulement')
        d = self.data or {}
        self.name = d.get('perso', key.capitalize())
        self.faces = faces_of(d.get('regarde_par_defaut'), faces_of(DEFAUT_REGARDE.get(key, 'G')))
        self.height = d.get('hauteur_debout_px')
        self.anims = {}
        self.poses = {}
        self.effects = {}
        self.avoid = {}
        for a in d.get('animations', []) or []:
            try:
                self._add(a.get('nom'), a.get('images', []), a.get('regarde'), a.get('fps_conseille'), a.get('boucle'),
                          a.get('impact'), a.get('ancre'), a.get('categorie'), a.get('description', ''), a.get('interdit', ''))
            except Exception as ex:
                warnings.warn(f'{key}: animation {a.get("nom")} ignorée ({ex})')
        for p in d.get('poses_fixes', []) or []:
            if p.get('image') in self.boxes:
                self.poses[p['nom']] = dict(image=p['image'], faces=faces_of(p.get('regarde'), self.faces), ancre=p.get('ancre', 'pieds'),
                                            description=p.get('description', ''), usage=p.get('usage', ''))
        for e in d.get('effets', []) or []:
            self.effects[e.get('nom')] = [i for i in e.get('images', []) if i in self.boxes]
        for e in d.get('a_eviter', []) or []:
            if isinstance(e, dict) and e.get('image'): self.avoid[e['image']] = e.get('raison', '')
        self.manque = d.get('manque', [])
        best = d.get('meilleure_pose_dialogue')
        if best in self.boxes: self.stand_id = best
        elif 'idle' in self.anims: self.stand_id = self.anims['idle']['frames'][0]
        else: self.stand_id = 'r0_0' if 'r0_0' in self.boxes else next(iter(self.boxes))

    # ------------------------------------------------------------------ définitions
    def _add(self, name, images, regarde=None, fps=None, boucle=None, impact=None, ancre=None, categorie=None, desc='', interdit=''):
        ids = self.resolve(images)
        if not ids: raise ValueError('aucune image valide')
        self.anims[name] = dict(frames=ids, fps=float(fps) if fps else 10.0, loop=BOUCLE.get(str(boucle).lower(), 'once') if boucle else 'once',
                                boucle=boucle or 'non', faces=faces_of(regarde, self.faces), contact=impact, ancre=ancre or 'pieds',
                                categorie=categorie, desc=desc, interdit=interdit)
        return self.anims[name]

    def define(self, name, images, regarde=None, fps=10, boucle='non', impact=None, ancre='pieds', categorie=None, desc=''):
        """Déclare (ou remplace, pour cette exécution seulement) une animation à partir d'ids de boxes.json.
        boucle : 'propre' (se répète proprement) | 'non' | 'pingpong'. impact = index dans images."""
        return self._add(name, images, regarde, fps, boucle, impact, ancre, categorie, desc)

    def define_pose(self, name, image, regarde=None, ancre='pieds'):
        self.poses[name] = dict(image=self.resolve(image)[0], faces=faces_of(regarde, self.faces), ancre=ancre, description='', usage='')
        return self.poses[name]

    # ------------------------------------------------------------------ résolution
    def is_id(self, s):
        return isinstance(s, str) and s in self.boxes

    def resolve(self, spec):
        """nom d'animation | nom de pose | id | plage | liste de tout ça -> liste d'ids (ordre de lecture)"""
        if spec is None: return []
        if isinstance(spec, (list, tuple)):
            out = []
            for s in spec: out += self.resolve(s)
            return out
        s = str(spec)
        if s in self.anims: return list(self.anims[s]['frames'])
        if s in self.poses: return [self.poses[s]['image']]
        if s in self.boxes: return [s]
        if s in self.alias: return [self.alias[s]]
        m = _RANGE1.match(s)
        if m:
            r, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
            step = 1 if b >= a else -1
            return [f'r{r}_{k}' for k in range(a, b + step, step) if f'r{r}_{k}' in self.boxes]
        m = _RANGE2.match(s)
        if m:
            r0, k0, r1, k1 = (int(g) for g in m.groups())
            out = []
            for r in range(r0, r1 + 1):
                for i in self.rows.get(r, []):
                    k = self.boxes[i]['k']
                    if (r > r0 or k >= k0) and (r < r1 or k <= k1): out.append(i)
            return out
        raise KeyError(f'{self.key}: « {s} » n\'est ni une animation, ni une pose, ni un id de boxes.json')

    def anim(self, spec, faces=None):
        """-> dict(frames, fps, loop, faces, contact, ancre, categorie…) pour un nom d'animation, une pose ou des ids bruts"""
        if isinstance(spec, str) and spec in self.anims: return self.anims[spec]
        if isinstance(spec, str) and spec in self.poses:
            p = self.poses[spec]
            return dict(frames=[p['image']], fps=0.0, loop='once', boucle='non', faces=p['faces'], contact=None, ancre=p['ancre'],
                        categorie='pose', desc=p.get('description', ''), interdit='')
        ids = self.resolve(spec)
        return dict(frames=ids, fps=10.0, loop='once', boucle='non', faces=faces_of(faces, self.faces), contact=None, ancre=None,
                    categorie=None, desc='ids bruts', interdit='')

    def has(self, name):
        return name in self.anims or name in self.poses

    def first(self, *names):
        """premier nom (animation ou pose) qui existe dans le catalogue, sinon None"""
        for n in names:
            if n and self.has(n): return n
        return None

    def impact(self, name):
        return self.anims[name].get('contact') if name in self.anims else None

    def crop(self, i):
        b = self.boxes[i]
        return self.img[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['w']].copy()

    def check(self, verbose=True):
        """garde-fou : ids inconnus, images « à éviter » utilisées, impact hors limites, boucle douteuse"""
        pb = []
        for n, p in self.poses.items():            # « à éviter » = jamais en image fixe (dans une animation, c'est permis)
            if p['image'] in self.avoid: pb.append(f'pose {n}: {p["image"]} est « à éviter » ({self.avoid[p["image"]]})')
        if self.stand_id in self.avoid: pb.append(f'meilleure_pose_dialogue {self.stand_id} est « à éviter »')
        for n, a in self.anims.items():
            c = a.get('contact')
            if c is not None and not (0 <= int(c) < len(a['frames'])): pb.append(f'{n}: impact {c} hors limites')
            if a.get('categorie') in ('attaque', 'degat', 'ko', 'mort') and a['loop'] == 'loop': pb.append(f'{n}: {a["categorie"]} en boucle')
        if verbose:
            for p in pb: print(f'  [catalogue {self.key}] {p}')
        return pb

    def summary(self):
        src = os.path.relpath(self.path, paths.ROOT) if self.data else 'aucun catalogue (ids bruts)'
        return f'{self.key}: {len(self.boxes)} images, {len(self.anims)} animations, {len(self.poses)} poses, regarde {self.faces}, source {src}'


_CATS = {}


def get(key):
    c = _CATS.get(key)
    if c is None:
        c = _CATS[key] = Catalog(key)
    return c


def reload(key=None):
    """recharger après qu'un autre agent a mis à jour catalogue/<clé>.json"""
    if key is None: _CATS.clear()
    else: _CATS.pop(key, None)
