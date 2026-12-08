"""KIT DU FILM 2 — « FPE : Le Dernier Fondateur — Le Grand Raid II » (au-dessus de engine/kit.py).

Les DIALOGUES ne sont JAMAIS retapés dans les scènes : le script de l'utilisateur est découpé en battements numérotés
(tools/film2_parse.py -> story/film2/scenes/sNN.json) et une scène joue la réplique du battement #i avec F.L(i).
Le texte affiché est donc celui du script, mot pour mot, découpé en cartons de sous-titres lisibles (2 lignes max).

    from engine import kit, film2
    D, S = kit.scene(60, vue=…)                  # (ou le décor réaliste : voir engine/DECOR2.md)
    F = film2.Film(D, 7)                         # scène 7
    E = F.acteur('Evan', x=-40, face=1)          # planche par défaut du perso (Evan -> evan2) ; cle='darkevan' pour une forme
    def main():
        yield from F.L(3, pose='bras_croises', cadre='gros')     # réplique du battement #3 (bloquant)
        n = F.bg(4)                              # réplique lancée EN FOND pendant une action -> nb d'images
        yield F.carte(5, style='alerte')         # texte d'interface du script (STATUT, COMPTEUR…) -> nb d'images
        F.fin()                                  # vérifie que toutes les répliques de la scène ont été jouées, dans l'ordre
"""
import json, os, re, unicodedata
from . import kit, ui, moves, paths, sprites

FILM = 'FPE : Le Dernier Fondateur — Le Grand Raid II'
OUT = os.path.join(paths.OUT, 'film2')
SCENES = os.path.join(paths.ROOT, 'story', 'film2', 'scenes')
kit.OUT_FILM = OUT                      # kit.run écrit dans out/film2/
# Tempo : dialogues posés (demande : « rapide pour les combats, PAS rapide pour les dialogues »)
kit.TEMPO_DIALOGUE = 1.15
kit.PAUSE_DIALOGUE = 10

# ---------------------------------------------------------------------------------------------- personnages
# nom du script (minuscules sans accent) -> (clé de perso pour sous-titres/voix, clé de planche par défaut)
PERSO = {
    'evan': ('evan', 'evan2'), 'ink': ('ink', 'ink'), 'ashura': ('ashura', 'ashura'), 'luna': ('luna', 'luna'),
    'erzo': ('erzo', 'erzo'), 'hanane': ('hanane', 'hanane'), 'sasaki': ('sasaki', 'sasaki'), 'darky': ('darky', 'darky'),
    'chann': ('chann', 'chann'), 'chronox': ('chronox', 'chronox'), 'metallix': ('metallix', 'metallix2'),
    'le maitre': ('maitre', 'maitre'), 'administrateur': ('admin', 'sans'), 'itsu': ('itsu', 'itsu'),
    'fondateur 1': ('fondateur1', 'fond1'), 'fondateur 2': ('fondateur2', 'fond2'), 'fondateur': ('fondateur', 'fond3'),
    'organisateur': ('organisateur', None), 'moderateur': ('moderateur', None), 'membre inconnu': ('membre', None),
}
# formes : clé de planche à passer à F.acteur(…, cle=…)
FORMES = {'evan': ('evan2', 'darkevan', 'superevan'), 'ashura': ('ashura', 'darkashura', 'superashura'),
          'ink': ('ink', 'superink'), 'erzo': ('erzo', 'hypererzo'), 'hanane': ('hanane', 'superhanane'),
          'luna': ('luna',), 'chronox': ('chronox', 'chronox2'), 'metallix': ('metallix2', 'supermetallix')}
# sous-titres « Nom: texte » : (nom affiché, remplissage, contour) — nouveaux persos du film 2
SUB2 = {
    'chann': ('Chann', '#ffe0b0', '#9a4f16'),
    'chronox': ('Chronox', '#cfa6ff', '#2a0050'),
    'maitre': ('Le Maître', '#f4e6b4', '#5c4a14'),
    'admin': ('Administrateur', '#ffffff', '#4a56d8'),
    'itsu': ('Itsu', '#a8d4ff', '#12325e'),
    'fondateur1': ('Fondateur 1', '#e9e9e9', '#3a3a3a'),
    'fondateur2': ('Fondateur 2', '#d8e6d0', '#2f3f2a'),
    'fondateur': ('Fondateur', '#e6dccb', '#40382a'),
    'organisateur': ('Organisateur', '#ffd0e6', '#7a1f4c'),
    'moderateur': ('Modérateur', '#c8f0ee', '#1d5a57'),
    'membre': ('Membre inconnu', '#dddddd', '#444444'),
}
ui.SUB.update(SUB2)
kit.PERSOS = tuple(kit.PERSOS) + tuple(k for k in SUB2 if k not in kit.PERSOS)
_V = 'assets/sfx/voix/film2/'
# petites voix v2 : vrais enregistrements libres (assets/sfx/voix/film2/catalog.json, LISEZ-MOI.txt), y compris pour les
# persos principaux (les originaux des vidéos contiennent de la musique de fond) ; ordre d'alternance, la plus neutre d'abord
VOIX2 = {k: [f'{_V}{k}_v2_{n}.wav' for n in ns] for k, ns in {
    'chann': (1, 2), 'chronox': (7, 5, 8), 'maitre': (10, 8, 9), 'admin': (1, 2), 'itsu': (1, 2), 'fondateur1': (1, 2),
    'fondateur2': (1, 2), 'fondateur': (1,), 'organisateur': (2, 1), 'moderateur': (1,), 'membre': (1,),
    'evan': (2, 1, 3, 4), 'ashura': (1, 2, 3, 4), 'erzo': (1, 2, 3), 'luna': (1, 2, 3), 'ink': (1, 2, 3), 'darky': (2, 1, 3),
    'hanane': (2, 3, 4)}.items()}
kit.VOIX.update(VOIX2)
# petite voix imposée pour quelques cartons (index dans VOIX2[perso]) : le ricanement de Chronox (2) seulement sur ses répliques
# moqueuses, son « Hmmm… » neutre (0) sur la surprise, la défaite et les ordres secs ; les autres cartons suivent l'alternance
VOIX2_REPLIQUE = {('chronox', t): 0 for t in (
    "Stop.", "Je vois.", "Débarrasse-toi de lui.", "Metallix.", "Qu'est-ce que...?", "Qu'est-ce que...", "Toi...", "...?", "NON !",
    "IMPOSSIBLE !", "IMPOSSIIIIIBLE !", "Hum ?", "Lâche-moi.", "Tu as détruit mon Metallix...", "VOUS N'ÊTES QUE DES MEMBRES !",
    "Intéressant.", "Quelle perte de temps.", "Il s'enfuit ?")}
VOIX2_REPLIQUE.update({('chronox', t): 2 for t in (
    "Vous m'amusez.", "JE N'AI AUCUNE LIMITE !", "Tu vas disparaître avec ton serveur !", "Félicitations.", "Un fondateur de moins.",
    "C'est tout ?", "Combien de fois devrai-je vous vaincre ?", "C'est beaucoup mieux.", "Voilà qui devient intéressant.")})
# couleur des effets par planche
moves.SCHEME.update({'evan2': 'blue', 'darkevan': 'purple', 'darkashura': 'red', 'chann': 'gold', 'chronox': 'purple',
                     'chronox2': 'purple', 'metallix2': 'red', 'supermetallix': 'gold', 'sans': 'cyan', 'superevan': 'gold',
                     'superashura': 'gold', 'superink': 'cyan', 'hypererzo': 'fire', 'superhanane': 'green', 'maitre': 'gold',
                     'itsu': 'blue', 'alfa': 'white'})
# hauteur debout visée en « pixels film » (Evan film 1 = 99, Metallix film 1 = 108 ; 1 unité monde = 3 pixels film)
# -> échelle de chaque nouvelle planche (unités monde par pixel de planche)
HAUTEUR = {'evan2': 99, 'darkevan': 105, 'superevan': 105, 'darkashura': 105, 'superashura': 105, 'chann': 90, 'chronox': 105,
           'chronox2': 111, 'metallix2': 108, 'supermetallix': 108, 'sans': 84}


def _echelles():
    for cle, h in HAUTEUR.items():
        f = os.path.join(paths.ROOT, 'catalogue', cle + '.json')
        try:
            px = json.load(open(f, encoding='utf-8')).get('hauteur_debout_px')
            if not px: continue
            defaut = px * (2 if px >= 42 else 3)                # taille « pixels film » avec l'échelle de sa famille
            if abs(defaut - h) / float(h) > 0.12:               # trop loin de la taille voulue : échelle imposée
                sprites.SCALE[cle] = round(h / 3.0 / float(px), 4)
        except Exception:
            pass


_echelles()


def _cle(nom):
    s = unicodedata.normalize('NFD', nom.strip().lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def est_ui(b):
    """battement « réplique » qui est en fait un TEXTE D'INTERFACE (intitulé inconnu des persos : STATUT, COMPTEUR…)"""
    return b['t'] == 'rep' and _cle(b['qui']) not in PERSO


# ---------------------------------------------------------------------------------------------- cartons de sous-titres
_FIN = re.compile(r'(?<=[.!?…»])\s+')
_VIRG = re.compile(r'(?<=[,;:])\s+')


def _tient(nom, txt, maxw=None):
    st = ui.SUB_STYLE
    return bool(ui.split_lines(f'{nom}: {txt}', st['font'], st['min_size'], maxw or st['maxw'], 2, 16))


def cartons(nom, texte, maxw=None):
    """découpe une réplique en cartons qui tiennent chacun sur 2 lignes à la plus petite taille de sous-titre ;
    coupe d'abord aux fins de phrase, puis aux virgules, puis entre deux mots. Le texte n'est jamais modifié."""
    if _tient(nom, texte, maxw): return [texte]
    out = []

    def pousse(segs, sous):
        cur = ''
        for s in segs:
            essai = (cur + ' ' + s).strip()
            if _tient(nom, essai, maxw): cur = essai; continue
            if cur: out.append(cur); cur = ''
            if _tient(nom, s, maxw): cur = s
            elif sous: pousse(sous(s), None if sous is _mots else _mots)
            else: out.append(s)                       # mot seul trop long (n'arrive pas)
        if cur: out.append(cur)

    def _mots(s): return s.split(' ')

    def _virg(s): return _VIRG.split(s)

    def sous_phrase(s): return _virg(s)

    segs = _FIN.split(texte)
    cur = ''
    for s in segs:
        essai = (cur + ' ' + s).strip()
        if _tient(nom, essai, maxw): cur = essai; continue
        if cur: out.append(cur); cur = ''
        if _tient(nom, s, maxw): cur = s
        else:
            c2 = ''
            for v in sous_phrase(s):
                e2 = (c2 + ' ' + v).strip()
                if _tient(nom, e2, maxw): c2 = e2; continue
                if c2: out.append(c2); c2 = ''
                if _tient(nom, v, maxw): c2 = v
                else:
                    c3 = ''
                    for w in v.split(' '):
                        e3 = (c3 + ' ' + w).strip()
                        if _tient(nom, e3, maxw): c3 = e3
                        else:
                            if c3: out.append(c3)
                            c3 = w
                    c2 = c3
            cur = c2
    if cur: out.append(cur)
    # évite un dernier carton d'un seul petit mot : on le rééquilibre avec le précédent
    if len(out) >= 2 and len(out[-1]) < 12:
        mots = (out[-2] + ' ' + out[-1]).split(' ')
        for k in range(len(mots) // 2, len(mots)):
            a, b = ' '.join(mots[:k]), ' '.join(mots[k:])
            if _tient(nom, a, maxw) and _tient(nom, b, maxw): out[-2:] = [a, b]; break
    assert ' '.join(out) == ' '.join(texte.split()), 'découpage infidèle'
    return out


def duree_carton(txt, premier=True):
    """images d'affichage d'un carton (rythme mesuré dans ses vidéos × kit.TEMPO_DIALOGUE)"""
    if premier: return kit.duree_lecture(txt)
    return max(30, int(round(kit.FPS * (0.45 + 0.041 * len(txt)) * kit.TEMPO_DIALOGUE)))


# ---------------------------------------------------------------------------------------------- la scène
class Film:
    def __init__(self, D, n):
        self.D = D; self.n = int(n)
        sc = json.load(open(os.path.join(SCENES, 's%02d.json' % self.n), encoding='utf-8'))
        self.titre = sc['titre']; self.acte = sc['acte']; self.b = sc['b']
        self.joue = []                       # numéros de battements joués, dans l'ordre
        self.A = {}                          # clé de perso -> acteur
        D.kit['film2'] = self

    # ---- distribution
    def acteur(self, nom, x=0.0, face=1, cle=None, d=0.0, pose=None, contour=None):
        """ajoute le personnage `nom` (nom du script : 'Evan', 'Le Maître'…) avec sa planche par défaut ou `cle`
        (forme : 'darkevan', 'chronox2', 'supermetallix'… ou toute planche pour un perso sans sprite)."""
        pk, base = PERSO.get(_cle(nom), (_cle(nom).replace(' ', ''), None))
        cle = cle or base
        if cle is None: raise ValueError(f'{nom} : pas de planche par défaut, passe cle=…')
        a = kit.acteur(self.D, cle, x, face, d, pose, contour)
        self.A[pk] = a
        return a

    def lie(self, nom, a):
        """associe un acteur existant (autre forme, silhouette…) au personnage `nom` pour ses répliques"""
        self.A[PERSO.get(_cle(nom), (_cle(nom).replace(' ', ''),))[0]] = a

    # ---- battements
    def bat(self, i):
        return self.b[i]

    def texte(self, i):
        return self.b[i]['x']

    def _rep(self, i):
        b = self.b[i]
        if b['t'] != 'rep': raise ValueError(f's{self.n:02d}#{i} n\'est pas une réplique ({b["t"]})')
        pk = PERSO.get(_cle(b['qui']), (None,))[0]
        return b, pk

    def duree(self, i, maxw=None):
        """images que prendra F.L(i) (cartons + pauses)"""
        b, pk = self._rep(i)
        nom = ui.SUB.get(pk, (b['qui'],))[0]
        cs = cartons(nom, b['x'], maxw)
        return sum(duree_carton(c, k == 0) + int(kit.PAUSE_DIALOGUE) for k, c in enumerate(cs))

    def L(self, i, acteur=None, pose=None, geste=None, fps=None, apres=None, cadre=None, pos=None, vol=None, pause=None,
          maxw=None, **kw):
        """GÉNÉRATEUR bloquant : joue la réplique du battement #i, mot pour mot (`yield from F.L(i, …)`).
        acteur : par défaut celui du personnage (F.acteur / F.lie) ; pose = image fixe tenue pendant toute la réplique ;
        geste = animation jouée UNE fois au début ; apres = pose après la réplique (sinon retour à l'image d'avant).
        cadre='gros' : gros plan sur celui qui parle (sinon cadre toi-même avec kit.gros_plan / champ / plan_a_deux…).
        pos : 'bas' | 'haut' | 'cri' ; pause : images de respiration après la réplique (défaut kit.PAUSE_DIALOGUE)."""
        D = self.D
        b, pk = self._rep(i)
        if pk is None: raise ValueError(f's{self.n:02d}#{i} : « {b["qui"]} » est un texte d\'interface -> F.carte({i})')
        self.joue.append(i)
        a = acteur if acteur is not None else self.A.get(pk)
        mode = _cle(b.get('mode', ''))
        if vol is None: vol = 0.5 if mode in ('a voix basse', 'dans sa tete', 'au loin') else 0.9
        if a is None or mode == 'narration': a = None if mode == 'narration' else a
        if cadre == 'gros' and a is not None: kit.gros_plan(D, a)
        nom = ui.SUB.get(pk, (b['qui'],))[0]
        cs = cartons(nom, b['x'], maxw)
        prev = (a.gk, a.faces, a.air) if a is not None else None
        tok = None
        if a is not None:
            if geste: a.play(geste, fps=fps, loop='once')
            elif pose: a.pose(pose)
            tok = a.frames
        for k, c in enumerate(cs):
            d = duree_carton(c, k == 0)
            kv = kw if 'voix' in kw or (pk, c) not in VOIX2_REPLIQUE else dict(kw, voix=VOIX2_REPLIQUE[(pk, c)])
            kit.replique(D, pk, c, acteur=a, dur=d, pos=pos, vol=vol if k == 0 else vol * 0.7, **kv)
            yield d + int(kit.PAUSE_DIALOGUE if pause is None or k < len(cs) - 1 else pause)
        if a is not None and (pose or geste or apres) and a.frames is tok:
            if apres: a.pose(apres)
            elif prev: a.raw(prev[0], prev[1], prev[2])

    def bg(self, i, **kw):
        """lance la réplique #i EN FOND (pendant une action) -> nombre d'images qu'elle durera"""
        n = self.duree(i, kw.get('maxw'))
        kit.maintenant(self.D, self.L(i, **kw))
        return n

    def carte(self, i, style='info', pos='haut', dur=None, slot=0, son=None, label=None, **kw):
        """affiche le TEXTE D'INTERFACE du battement #i (ex. « STATUT : … ») dans un carton système, mot pour mot.
        -> nombre d'images. style : info | alerte | ok | role | sombre | neutre ; pos : haut | centre | bas | hd | hg."""
        b = self.b[i]
        if b['t'] != 'rep': raise ValueError(f's{self.n:02d}#{i} n\'est pas un texte d\'interface')
        self.joue.append(i)
        d = int(dur or max(75, kit.duree_lecture(b['qui'] + b['x']) + 20))
        self.D.ui('carte', d, label=label if label is not None else b['qui'], text=b['x'], style=style, pos=pos, slot=slot, **kw)
        if son: kit.sfx(self.D, son, 0.7)
        return d

    def info(self, label, texte, style='info', pos='haut', dur=90, slot=0, **kw):
        """carton système libre (texte d'interface qui n'est PAS une réplique du script : nom de lieu, compteur…)"""
        self.D.ui('carte', int(dur), label=label, text=texte, style=style, pos=pos, slot=slot, **kw)
        return int(dur)

    def fin(self, sauf=()):
        """à appeler en fin de scène : signale les répliques du script non jouées, jouées deux fois ou dans le désordre"""
        attendu = [b['i'] for b in self.b if b['t'] == 'rep' and b['i'] not in sauf]
        manq = [i for i in attendu if i not in self.joue]
        dbl = sorted({i for i in self.joue if self.joue.count(i) > 1})
        if manq: kit.avertir(self.D, f's{self.n:02d} : répliques NON jouées : {manq}')
        if dbl: kit.avertir(self.D, f's{self.n:02d} : répliques jouées plusieurs fois : {dbl}')
        if self.joue != sorted(self.joue): kit.avertir(self.D, f's{self.n:02d} : répliques dans le désordre : {self.joue}')
        return not (manq or dbl)


def run(build_fn, nom, **kw):
    """comme kit.run, vers out/film2/<nom>.mp4"""
    os.makedirs(OUT, exist_ok=True)
    kw.setdefault('titre', FILM + ' — ' + nom)
    return kit.run(build_fn, nom, **kw)
