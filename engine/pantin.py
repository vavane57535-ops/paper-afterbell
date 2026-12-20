"""PANTINS — sprites RECONSTRUITS du film 3 (« désarticuler les sprites, créer ses propres positions, sans faire des monstres »).

Un pantin = les morceaux d'un perso découpés dans SES vraies images de planche (tête, torse, poing, main, chaussure…),
ré-assemblés dans une pose inventée ; bras et jambes sont redessinés au pixel (2 os + contour), comme le font les animateurs
de sprites. Chaque pose devient une IMAGE NORMALE de la planche (id « p… ») : tout le moteur (contact au pixel, ombres,
contour lumineux, miroir, caméra) marche sans rien changer, et une animation de pantin se joue comme une animation du catalogue.

    from engine import pantin
    R = pantin.rig('erzo')                       # lit assets/pantins/erzo.json, déclare ses poses et animations (« p_… »)
    a.play('p_crochet_corps')                    # comme n'importe quelle animation ; contact = image d'impact
    gk = R.image({'base': 'garde', 'main_av': [9, 2]})     # une pose à la volée -> id d'image (a.raw(gk))
    R.point(gk, 'main_av')                       # (x vers l'avant, y vers le haut) depuis l'ancre : pour accrocher une saisie

Repère d'une pose : unités = pixels de planche ; origine = point du SOL sous le bassin ; x = vers l'AVANT (le perso regarde à
droite), y = vers le HAUT. Angles en degrés, positifs = penché vers l'AVANT.
Garde-fous : la tête est TOUJOURS posée sur le cou du torse (pas de tête volante) ; un bras / une jambe ne dépasse jamais sa
longueur (la main ou le pied est ramené à portée) ; le torse ne penche pas au-delà de ±limite sans `libre`.

Format de assets/pantins/<clé>.json : voir assets/pantins/LISEZMOI.md. Planche de contrôle : tools/pantin_planche.py <clé>.
"""
import hashlib, json, math, os
import numpy as np
from . import paths, sprites
from .sprites import Frame

DIR = os.path.join(paths.ROOT, 'assets', 'pantins')
N = 160                      # côté du canevas de montage (px de planche)
OX, OY = 80, 124             # ancre (sol sous le bassin) dans le canevas
_RIGS = {}

EASES = {
    'lin': lambda u: u,
    'in': lambda u: u * u * u,
    'out': lambda u: 1 - (1 - u) ** 3,
    'io': lambda u: u * u * (3 - 2 * u),
    'snap': lambda u: 1 - (1 - u) ** 5,
    'recul': lambda u: u * u * (2.70158 * u - 1.70158),        # anticipation : part d'abord en arrière
    'rebond': lambda u: 1 + 2.70158 * (u - 1) ** 3 + 1.70158 * (u - 1) ** 2,   # dépasse puis revient
}
MEMBRES = ('main_av', 'main_ar', 'pied_av', 'pied_ar')
DEFAUT = {
    'bassin': [0.0, 9.0], 'torse': 0.0, 'tete': 0.0, 'tete_img': 'tete', 'torse_img': 'torse',
    'main_av': [5.0, -3.0], 'main_ar': [4.0, -3.0], 'main_av_img': 'poing', 'main_ar_img': 'poing',
    'main_av_rot': 0.0, 'main_ar_rot': 0.0, 'coude_av': 1, 'coude_ar': 1,
    'main_av_ech': 1.0, 'main_ar_ech': 1.0, 'pied_av_ech': 1.0, 'pied_ar_ech': 1.0, 'tete_ech': 1.0,
    'pied_av': [3.0, 0.0], 'pied_ar': [-3.0, 0.0], 'pied_av_img': 'pied', 'pied_ar_img': 'pied',
    'pied_av_rot': 0.0, 'pied_ar_rot': 0.0, 'genou_av': 1, 'genou_ar': 1,
    'ordre': ['bras_ar', 'jambe_ar', 'torse', 'tete', 'jambe_av', 'bras_av'],
    'libre': False,
}
_NUM2 = ('bassin', 'main_av', 'main_ar', 'pied_av', 'pied_ar')
_NUM1 = ('torse', 'tete', 'main_av_rot', 'main_ar_rot', 'pied_av_rot', 'pied_ar_rot', 'main_av_ech', 'main_ar_ech', 'pied_av_ech',
         'pied_ar_ech', 'tete_ech')


def _rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c[:3])


class Rig:
    def __init__(self, cle, chemin=None):
        self.cle = cle
        self.chemin = chemin or os.path.join(DIR, cle + '.json')
        self.d = json.load(open(self.chemin, encoding='utf-8'))
        self.planche = self.d.get('planche', cle)
        self.sh = sprites.sheet(self.planche)
        self.membres = self.d['membres']
        self.lim_torse = float(self.d.get('limite_torse', 70.0))
        self.parts = {n: self._coupe(n, p) for n, p in self.d['parts'].items()}
        self.poses = {}
        for n, p in self.d.get('poses', {}).items(): self.poses[n] = p
        self.points = {}                 # id d'image -> {nom: (x, y)} articulations, depuis l'ancre (x avant, y haut)
        self._ids = {}                   # empreinte de pose -> id
        self.avert = []
        self.anims = {}
        for n in self.poses:             # chaque pose nommée = pose fixe « p_<nom> » du catalogue
            self.sh.cat.define_pose('p_' + n, self.image(n), regarde='D')
        for n, a in self.d.get('anims', {}).items():
            self.anim(n, a['cles'], impact=a.get('impact'), pas=a.get('pas', 1), boucle=a.get('boucle', 'non'),
                      trainee=a.get('trainee', True), categorie=a.get('categorie'), desc=a.get('desc', ''))

    # ------------------------------------------------------------------ morceaux
    def _coupe(self, nom, p):
        """morceau découpé dans une image de la planche (repère de l'image normalisée : regarde à DROITE, rognée)"""
        if p.get('pixels'):                              # petit morceau redessiné au pixel dans la palette du perso
            pal = {k: (*_rgb(v), 255) for k, v in p['palette'].items()}
            rows = p['pixels']
            src = np.zeros((len(rows), max(len(r) for r in rows), 4), np.uint8)
            for y, r in enumerate(rows):
                for x, ch in enumerate(r):
                    if ch in pal: src[y, x] = pal[ch]
        else:
            src = self.sh.frame(p['image']).rgba
        H, W = src.shape[:2]
        m = np.zeros((H, W), bool)
        for (x, y, w, h) in (p.get('rects') or [p.get('rect', [0, 0, W, H])]):
            m[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = True
        for (x, y, w, h) in p.get('sans', []):
            m[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = False
        if p.get('couleurs'):
            keep = np.zeros((H, W), bool)
            for c in p['couleurs']:
                r, g, b = _rgb(c); keep |= (src[..., 0] == r) & (src[..., 1] == g) & (src[..., 2] == b)
            m &= keep
        if p.get('composante') is not None:          # ne garder que la composante connexe qui contient ce pixel
            from scipy import ndimage as ndi
            lab, _ = ndi.label(m & (src[..., 3] > 0), structure=np.ones((3, 3)))
            cx, cy = p['composante']
            m &= (lab == lab[cy, cx]) & (lab > 0)
        img = src.copy(); img[~m] = 0
        for (x, y) in p.get('efface', []): img[y, x] = 0
        for (x, y, c) in p.get('ajoute', []): img[y, x] = (*_rgb(c), 255)
        ys, xs = np.where(img[..., 3] > 0)
        if not len(xs): raise ValueError(f'pantin {self.cle}: morceau « {nom} » vide')
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        img = np.ascontiguousarray(img[y0:y1, x0:x1])
        if p.get('miroir'): img = np.ascontiguousarray(img[:, ::-1]); flip = True
        else: flip = False

        def loc(pt):
            x, y = pt[0] - x0, pt[1] - y0
            if flip: x = (x1 - x0) - x
            return (float(x), float(y))
        out = dict(rgba=img, pivot=loc(p['pivot']), pts={k: loc(v) for k, v in p.get('points', {}).items()})
        op = img[img[..., 3] > 0][:, :3]
        cols, n = np.unique(op.reshape(-1, 3), axis=0, return_counts=True)
        lum = cols.astype(int).sum(1)
        ok = lum > 150                                   # couleur dominante hors contour sombre (pour les traînées)
        out['dominante'] = tuple(int(v) for v in (cols[ok][n[ok].argmax()] if ok.any() else cols[n.argmax()]))
        return out

    # ------------------------------------------------------------------ poses
    def pose(self, p):
        """pose complète (dict) à partir d'un nom, d'un dict partiel (clé « base » = pose de départ) ou d'une pose complète"""
        if isinstance(p, str):
            if p not in self.poses: raise KeyError(f'pantin {self.cle}: pose « {p} » inconnue ({sorted(self.poses)})')
            return self.pose(self.poses[p])
        if p.get('_complet'): return p
        base = self.pose(p['base']) if p.get('base') else dict(DEFAUT, **self.d.get('defaut', {}))
        out = dict(base)
        for k, v in p.items():
            if k != 'base': out[k] = v
        out['_complet'] = True
        return out

    @staticmethod
    def melange(a, b, u):
        """interpolation de deux poses complètes (les images, l'ordre et les sens de pliage basculent à mi-chemin)"""
        out = dict(a if u < 0.5 else b)
        for k in _NUM2:
            out[k] = [a[k][0] + (b[k][0] - a[k][0]) * u, a[k][1] + (b[k][1] - a[k][1]) * u]
        for k in _NUM1:
            out[k] = a[k] + (b[k] - a[k]) * u
        return out

    # ------------------------------------------------------------------ rendu d'une pose
    def _squelette(self, P):
        """-> points (repère pose : x avant, y haut) : cou, épaules, hanches, coudes, genoux, mains, pieds"""
        T = self.parts[P['torse_img']]
        ang = max(-self.lim_torse, min(self.lim_torse, P['torse'])) if not P.get('libre') else P['torse']
        th = -math.radians(ang)                       # penché vers l'avant = sens horaire à l'écran
        c, s = math.cos(th), math.sin(th)
        bx, by = P['bassin']
        px, py = T['pivot']

        def tors(pt):                                 # point du morceau « torse » (px image, y bas) -> repère pose
            dx, dy = pt[0] - px, -(pt[1] - py)
            return (bx + dx * c - dy * s, by + dx * s + dy * c)
        K = {'cou': tors(T['pts']['cou'])}
        for cote in ('av', 'ar'):
            ep = tors(T['pts']['epaule_' + cote]); ha = tors(T['pts']['hanche_' + cote])
            mb, mj = self.membres['bras'], self.membres['jambe']
            cible = (ep[0] + P['main_' + cote][0], ep[1] + P['main_' + cote][1])
            co, ma = _ik(ep, cible, mb['l1'], mb['l2'], -P['coude_' + cote], P.get('libre'))
            # pied : son pivot est la SEMELLE (y = 0 : posé au sol) ; la jambe s'attache à sa « cheville »
            pp = self.parts[P[f'pied_{cote}_img']]
            ch = pp['pts'].get('cheville', pp['pivot']); e = P[f'pied_{cote}_ech']
            dx, dy = (ch[0] - pp['pivot'][0]) * e, -(ch[1] - pp['pivot'][1]) * e
            tp = -math.radians(P[f'pied_{cote}_rot']); cp, sp = math.cos(tp), math.sin(tp)
            off = (dx * cp - dy * sp, dx * sp + dy * cp)
            pied = tuple(P['pied_' + cote])
            ge, chv = _ik(ha, (pied[0] + off[0], pied[1] + off[1]), mj['l1'], mj['l2'], P['genou_' + cote], P.get('libre'))
            pi = (chv[0] - off[0], chv[1] - off[1])
            K.update({'epaule_' + cote: ep, 'coude_' + cote: co, 'main_' + cote: ma, 'hanche_' + cote: ha, 'genou_' + cote: ge,
                      'pied_' + cote: pi, 'cheville_' + cote: chv})
        K['_th'] = th; K['_ang'] = ang
        return K

    def rend(self, P, trainees=()):
        """pose complète -> (rgba rogné, ax, ay, points). trainees = [(p0, p1, couleur, largeur)] dessinées sous les membres."""
        P = self.pose(P)
        K = self._squelette(P)
        can = np.zeros((N, N, 4), np.uint8)

        def bras(cote):
            mb = self.membres['bras']
            if mb.get('visible', True):
                _membre(can, [K['epaule_' + cote], K['coude_' + cote], K['main_' + cote]], mb, sombre=(cote == 'ar'))
            for (p0, p1, col, larg) in trainees:
                if p0[0] == 'main_' + cote: _trainee(can, p0[1], p1, col, larg)
            a = math.degrees(math.atan2(K['main_' + cote][1] - K['coude_' + cote][1], K['main_' + cote][0] - K['coude_' + cote][0]))
            part = self.parts[P[f'main_{cote}_img']]
            mir = abs(a) > 90.0                      # avant-bras vers l'arrière : main en MIROIR (jamais retournée tête en bas)
            if mir: a = a - 180.0 if a > 0 else a + 180.0
            if part.get('fixe') or self.d['parts'][P[f'main_{cote}_img']].get('fixe'): a = 0.0
            _pose_part(can, part, K['main_' + cote], -a + P[f'main_{cote}_rot'] * (-1 if mir else 1), P[f'main_{cote}_ech'],
                       sombre=(cote == 'ar') and self.d.get('assombrir_arriere', True), miroir=mir)

        def jambe(cote):
            mj = self.membres['jambe']
            if mj.get('visible', True):
                _membre(can, [K['hanche_' + cote], K['genou_' + cote], K['cheville_' + cote]], mj, sombre=(cote == 'ar'))
            for (p0, p1, col, larg) in trainees:
                if p0[0] == 'pied_' + cote: _trainee(can, p0[1], p1, col, larg)
            part = self.parts[P[f'pied_{cote}_img']]
            _pose_part(can, part, K['pied_' + cote], P[f'pied_{cote}_rot'], P[f'pied_{cote}_ech'],
                       sombre=(cote == 'ar') and self.d.get('assombrir_arriere', True))

        for couche in P['ordre']:
            if couche == 'torse': _pose_part(can, self.parts[P['torse_img']], P['bassin'], K['_ang'], 1.0)
            elif couche == 'tete':
                suit = float(self.d.get('tete_suit', 0.6))
                _pose_part(can, self.parts[P['tete_img']], K['cou'], K['_ang'] * suit + P['tete'], P['tete_ech'])
            elif couche == 'bras_av': bras('av')
            elif couche == 'bras_ar': bras('ar')
            elif couche == 'jambe_av': jambe('av')
            elif couche == 'jambe_ar': jambe('ar')
        ys, xs = np.where(can[..., 3] > 0)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        pts = {k: (float(v[0]), float(v[1])) for k, v in K.items() if not k.startswith('_')}
        pts['tete'] = (K['cou'][0], K['cou'][1] + 8.0)
        return np.ascontiguousarray(can[y0:y1, x0:x1]), OX - x0, OY - y0, pts

    def image(self, P, trainees=()):
        """pose -> id d'image enregistré dans la planche (déjà fait : rendu réutilisé)"""
        P = self.pose(P)
        h = hashlib.md5(json.dumps([{k: v for k, v in P.items() if k != '_complet'}, [list(map(str, t)) for t in trainees]],
                                   sort_keys=True, default=str).encode()).hexdigest()[:10]
        gk = self._ids.get(h)
        if gk: return gk
        rgba, ax, ay, pts = self.rend(P, trainees)
        gk = f'p{self.cle}_{h}'
        al = rgba[..., 3] > 0
        ys, xs = np.where(al)
        fr = Frame(rgba, ax, ay, xs.mean() + 0.5, ys.mean() + 0.5, gk)
        sh = self.sh
        for f in ('L', 'R'):
            for air in (False, True): sh.frames[(gk, f, air)] = fr
        sh.cat.boxes[gk] = dict(id=gk, row=9999, k=len(self._ids), x=0, y=0, w=1, h=1, pantin=True)
        self._ids[h] = gk; self.points[gk] = pts
        return gk

    def point(self, gk, nom):
        return self.points[gk][nom]

    # ------------------------------------------------------------------ animations
    def anim(self, nom, cles, impact=None, pas=1, boucle='non', trainee=True, categorie=None, desc=''):
        """Animation « p_<nom> » à 30 i/s. cles = [[pose, t, ease], …] : la pose est ATTEINTE à l'image t (0 pour la première),
        ease = lin | in | out | io | snap | recul | rebond (défaut « out » : départ vif, arrivée posée). impact = image (t) où
        le coup touche. pas = 2 : animé « sur deux » (une pose neuve toutes les 2 images). trainee : étire la main / le pied
        qui file (plus de 5 px entre deux images)."""
        K = [(self.pose(c[0]), int(c[1]), (c[2] if len(c) > 2 else 'out')) for c in cles]
        n = K[-1][1] + 1
        poses = []
        for t in range(n):
            tt = (t // pas) * pas if pas > 1 else t
            if impact is not None and t >= impact > tt: tt = impact          # l'image d'impact n'est jamais sautée
            j = max(i for i, k in enumerate(K) if k[1] <= tt)
            if j == len(K) - 1 or K[j][1] == tt: poses.append(K[j][0]); continue
            a, b = K[j], K[j + 1]
            u = EASES[b[2]]((tt - a[1]) / float(b[1] - a[1]))
            poses.append(self.melange(a[0], b[0], u))
        ids, prev = [], None
        for t, P in enumerate(poses):
            tr = []
            Kp = self._squelette(P)
            if trainee and prev is not None:
                for m in MEMBRES:
                    d = math.hypot(Kp[m][0] - prev[m][0], Kp[m][1] - prev[m][1])
                    if d > 5.0:
                        part = self.parts[P[m + '_img']]
                        tr.append(((m, prev[m]), Kp[m], part['dominante'], max(2, int(min(part['rgba'].shape[:2]) * 0.6))))
            ids.append(self.image(P, tr)); prev = Kp
        a = self.sh.cat.define('p_' + nom, ids, regarde='D', fps=30, boucle=boucle, impact=impact, ancre='pieds',
                               categorie=categorie or ('attaque' if impact is not None else None), desc=desc or f'pantin {self.cle}')
        self.anims[nom] = dict(ids=ids, impact=impact, n=n)
        return a


# ---------------------------------------------------------------------------------------------- outils de dessin
def _ik(p0, cible, l1, l2, sens, libre=False):
    """deux os : -> (articulation du milieu, bout). Le bout est ramené à portée (jamais de membre étiré), sauf libre."""
    dx, dy = cible[0] - p0[0], cible[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-6: dx, dy, d = 1e-3, -1.0, 1.0
    L = l1 + l2
    if d > L:
        if libre: l1, l2 = l1 * d / L, l2 * d / L
        else: cible = (p0[0] + dx * L / d, p0[1] + dy * L / d)
        d = min(d, L) if not libre else d
    if not sens:                                     # membre DROIT (raccourci si la cible est plus près) : pas de pli
        return ((p0[0] + cible[0]) / 2.0, (p0[1] + cible[1]) / 2.0), cible
    dd = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-3, d))
    a = math.acos(max(-1.0, min(1.0, (l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd))))
    b = math.atan2(dy, dx)
    return (p0[0] + l1 * math.cos(b + sens * a), p0[1] + l1 * math.sin(b + sens * a)), cible


def _px(p):
    return OX + p[0], OY - p[1]


def _masque_trait(pts, ep):
    m = np.zeros((N, N), bool)
    r0 = -(ep // 2); r1 = r0 + ep
    for (a, b) in zip(pts[:-1], pts[1:]):
        ax, ay = _px(a); bx, by = _px(b)
        n = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for i in range(n + 1):
            u = i / n
            x = int(math.floor(ax + (bx - ax) * u)); y = int(math.floor(ay + (by - ay) * u))
            m[max(0, y + r0):y + r1, max(0, x + r0):x + r1] = True
    return m


def _contour(m):
    o = np.zeros_like(m)
    o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    return o & ~m


def _membre(can, pts, spec, sombre=False):
    """bras / jambe au pixel : trait d'épaisseur `ep`, bord bas ombré, contour sombre autour"""
    ep = int(spec.get('ep', 2))
    m = _masque_trait(pts, ep)
    col = _rgb(spec['couleur']); omb = _rgb(spec.get('ombre', spec['couleur'])); ct = _rgb(spec.get('contour', '#101010'))
    if sombre and spec.get('couleur_ar'): col = _rgb(spec['couleur_ar']); omb = _rgb(spec.get('ombre_ar', spec['couleur_ar']))
    bas = m.copy(); bas[:-1] &= ~m[1:]                      # pixels dont le voisin du dessous est vide
    c = _contour(m)
    can[c] = (*ct, 255)
    can[m] = (*col, 255)
    if ep >= 2: can[bas & m] = (*omb, 255)


def _trainee(can, p0, p1, col, larg):
    m = _masque_trait([p0, p1], max(2, int(larg)))
    can[m & (can[..., 3] == 0)] = (*col, 255)
    c = _contour(m) & (can[..., 3] == 0)
    can[c] = (16, 16, 16, 255)


def _pose_part(can, part, at, angle, ech=1.0, sombre=False, miroir=False):
    """pose un morceau : son pivot va au point `at` (repère pose), tourné de `angle` degrés vers l'avant (plus proche
    voisin, pixels nets), agrandi de `ech`. miroir : retourné gauche-droite autour de son pivot."""
    img = part['rgba']; ph, pw = img.shape[:2]
    px, py = part['pivot']
    if miroir: img = img[:, ::-1]; px = pw - px
    cx, cy = _px(at); cx, cy = round(cx), round(cy)
    th = math.radians(angle)                                # horaire à l'écran
    c, s = math.cos(th), math.sin(th)
    R = int(math.ceil(math.hypot(max(px, pw - px), max(py, ph - py)) * ech)) + 2
    x0, x1, y0, y1 = max(0, cx - R), min(N, cx + R), max(0, cy - R), min(N, cy + R)
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    vx = xx + 0.5 - cx; vy = yy + 0.5 - cy
    sx = (vx * c + vy * s) / ech + px                        # rotation inverse
    sy = (-vx * s + vy * c) / ech + py
    ix = np.floor(sx).astype(int); iy = np.floor(sy).astype(int)
    ok = (ix >= 0) & (ix < pw) & (iy >= 0) & (iy < ph)
    src = img[np.clip(iy, 0, ph - 1), np.clip(ix, 0, pw - 1)]
    ok &= src[..., 3] > 0
    if sombre:
        src = src.copy(); src[..., :3] = (src[..., :3].astype(np.float32) * 0.80).astype(np.uint8)
    can[y0:y1, x0:x1][ok] = src[ok]


# ---------------------------------------------------------------------------------------------- accès
def rig(cle):
    """pantin d'une planche (chargé une fois ; ses poses et animations « p_… » sont alors dans le catalogue de la planche)"""
    if cle not in _RIGS: _RIGS[cle] = Rig(cle)
    return _RIGS[cle]


def existe(cle):
    return os.path.exists(os.path.join(DIR, cle + '.json'))


def recharge(cle=None):
    if cle is None: _RIGS.clear()
    else: _RIGS.pop(cle, None)
