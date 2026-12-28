"""Mobilier de la vallée : objets repris des autres lieux (lus dans leurs scripts sans lancer leur cuisson) et objets propres à la nuit abandonnée."""
import ast, builtins, os
from foret_mobilier import *; from foret_mobilier import _g
# monde vaste : petits biseaux supprimés, sommets des faces retirées oubliés
_bo, _br = Forme.boite, Forme.brut
def _boite(s, c, t, mat='uni', col='#ffffff', b=.008, *a, **k): return _bo(s, c, t, mat, col, 0 if b <= .012 or (b <= .02 and min(t) < .2) else b, *a, **k)
def _brut(s, v, n, u, f, *a, **k): v, n, u, f = [np.asarray(x) for x in (v, n, u, f)]; q, i = np.unique(f, return_inverse=True); return _br(s, v[q], n[q], u[q], i.reshape(f.shape), *a, **k) if len(q) < len(v) and len(u) == len(v) and not any(np.ndim(x) == 1 and len(x) == len(v) or np.ndim(x) == 2 for x in [*a, *k.values()] if not isinstance(x, str)) else _br(s, v, n, u, f, *a, **k)
Forme.boite, Forme.brut = _boite, _brut
_ici = os.path.dirname(os.path.abspath(__file__)); _arb = {}
def emprunte(fichier, *noms, **renomme):
    """Reprend des @meuble d'un autre script de lieu ; renomme : nom_ici='nom_là-bas'."""
    if fichier not in _arb:
        T = ast.parse(open(os.path.join(_ici, fichier + '.py')).read()); D = {}
        for q in T.body:
            if isinstance(q, ast.FunctionDef): D[q.name] = q
            elif isinstance(q, ast.Assign) and not any(isinstance(z, ast.Call) and getattr(z.func, 'id', '') in ('Monde', 'Mobilier') for z in ast.walk(q)):
                for c in q.targets:
                    for z in ast.walk(c):
                        if isinstance(z, ast.Name) and isinstance(z.ctx, ast.Store): D.setdefault(z.id, q)
        _arb[fichier] = (D, dict(globals()))
    D, ns = _arb[fichier]; garde = dict(F_)
    def prend(n):
        q = D[n]; loc = {z.arg for z in ast.walk(q) if isinstance(z, ast.arg)} | {z.id for z in ast.walk(q) if isinstance(z, ast.Name) and isinstance(z.ctx, ast.Store)}
        for z in ast.walk(q):
            if isinstance(z, ast.Name) and isinstance(z.ctx, ast.Load) and z.id in D and z.id not in loc and z.id not in vus and not (z.id in F_ and z.id in ns): vus.add(z.id); prend(z.id)
        exec(compile(ast.Module([q], []), fichier + '.py', 'exec'), ns)
    for ici, la in [(n, n) for n in noms] + list(renomme.items()):
        vus = {la}; avant = dict(F_); prend(la); f = F_[la]
        for k in list(F_):
            if k in avant: F_[k] = avant[k]
            elif k != ici: del F_[k]
        F_[ici] = f
def regle(portee, *noms, ombre=None):
    """Change la portée d'affichage (et l'ombre) de meubles existants : les lieux intérieurs sont vus de près."""
    for n in noms: f, s, o, d, p = F_[n]; F_[n] = (f, s, o if ombre is None else ombre, d, portee)
emprunte('campagne', 'outils_ferme', 'abreuvoir', 'epouvantail', 'puits', 'charrette', 'linge', 'roseaux', 'maison_vide', 'banc_eglise', 'autel', 'grande_croix', 'affut', 'chou', 'meule', 'pantin')
emprunte('ville', 'gravats', 'papiers', 'camion', 'sacs', 'projecteur', 'bus_renverse', 'morceau')
emprunte('rue', 'reverbere', 'cabine', 'velo', 'boite_lettres', 'chevalet', 'echafaudage', 'antenne', 'clim', 'store', 'barrage', 'valise', 'kiosque')
emprunte('ski_mobilier', 'panneau_route', 'sapin_neige', 'mort', 'muret', 'congere', 'gare', 'pylone', 'siege', 'tas_bois', 'tente', 'conserve', 'hachette', 'tertre', 'glissiere')
emprunte('chalet', 'fusil', 'bois_cerf', 'trophees', 'etabli', 'portemanteau')
emprunte('hopital', 'ambulance', 'brancard', 'fauteuil_roulant', 'vitrail', 'ange', 'cierge', 'flaque', 'crane', 'tas_os', 'telephone', 'gyrophare')
emprunte('labo', 'porte_blindee', 'chariot_outils')
emprunte('ecole', 'lettres', 'pilier_grille', 'grille_battant', 'fausse_fenetre', 'planches', 'range_velos', 'peluche', 'radiateur', grille_haute='grille')
emprunte('ferme_objets', 'hache', 'bache', 'roue', 'fourgon', 'seau', 'flaque_eau', 'armoire_outils')
emprunte('jardin', 'balancoire', 'feuilles_sol')
emprunte('sourire_objets', 'poutre_brulee', 'bidon', 'barricade')
def eteint_(nom, k_=0.):
    """Baisse (ou coupe) toutes les lueurs d'un meuble repris."""
    f, *k = F_[nom]
    def g(*a, **o): F = f(*a, **o); [x.__setitem__((slice(None), 1), x[:, 1] * k_) for x in F.X]; return F
    F_[nom] = (g, *k)
eteint_('camion'); eteint_('vitrail', .34)
# ── lettres peintes : traits plats, deux triangles chacun ──
TR = dict(A=[(0, 0, 1.8, 6), (1.8, 6, 3.6, 0), (.7, 2, 2.9, 2)], B=[(0, 0, 0, 6), (0, 6, 2.6, 5.8), (2.6, 5.8, 2.8, 3.4), (0, 3.1, 2.8, 3.1), (3.1, 2.8, 3., .3), (0, 0, 3., 0)], C=[(3.3, 5.6, .6, 6), (.3, 6, .2, 0), (.4, 0, 3.3, .4)], D=[(0, 0, 0, 6), (0, 6, 2.4, 5.7), (2.6, 5.6, 3.2, 3), (3.2, 3, 2.6, .4), (0, 0, 2.6, .3)], E=[(3, 0, 0, 0), (0, 0, 0, 6), (0, 6, 3, 6), (0, 3.1, 2.4, 3.1)], F=[(0, 0, 0, 6), (0, 6, 3, 6), (0, 3.1, 2.4, 3.1)], G=[(3.3, 5.6, .6, 6), (.3, 6, .2, 0), (.4, 0, 3.3, .2), (3.3, .2, 3.3, 2.6), (1.8, 2.6, 3.3, 2.6)], H=[(0, 0, 0, 6), (3.2, 0, 3.2, 6), (0, 3.1, 3.2, 3.1)], I=[(1.5, 0, 1.5, 6)], L=[(0, 6, 0, 0), (0, 0, 3, 0)], M=[(0, 0, 0, 6), (0, 6, 1.8, 2.4), (1.8, 2.4, 3.6, 6), (3.6, 6, 3.6, 0)], N=[(0, 0, 0, 6), (0, 6, 3.2, 0), (3.2, 0, 3.2, 6)], O=[(.3, 0, .2, 6), (.2, 6, 3.2, 5.8), (3.2, 5.8, 3.3, .2), (3.3, .2, .3, 0)], P=[(0, 0, 0, 6), (0, 6, 2.9, 5.8), (2.9, 5.8, 2.9, 3.2), (2.9, 3.2, 0, 3)], R=[(0, 0, 0, 6), (0, 6, 2.9, 5.8), (2.9, 5.8, 2.9, 3.2), (2.9, 3.2, 0, 3), (1.4, 3, 3.4, 0)], S=[(3.2, 5.6, .4, 6), (.3, 6, .2, 3.4), (.2, 3.4, 3.1, 2.8), (3.1, 2.8, 3.2, .3), (3.2, .3, .2, 0)], T=[(0, 6, 3.4, 6), (1.7, 6, 1.7, 0)], U=[(0, 6, .2, 0), (.2, 0, 3.2, 0), (3.2, 0, 3.2, 6)], V=[(0, 6, 1.7, 0), (1.7, 0, 3.4, 6)], X=[(0, 0, 3.2, 6), (0, 6, 3.2, 0)], Y=[(0, 6, 1.6, 3), (3.2, 6, 1.6, 3), (1.6, 3, 1.6, 0)], Z=[(0, 6, 3.2, 6), (3.2, 6, 0, 0), (0, 0, 3.2, 0)], Q=[(.3, 0, .2, 6), (.2, 6, 3.2, 5.8), (3.2, 5.8, 3.3, .2), (3.3, .2, .3, 0), (2, 1.6, 3.8, -.8)], J=[(2.6, 6, 2.6, .4), (2.6, .4, .2, 0)])
def ecrit(F, t, c, h, col='#e8e2d2', r=None, lueur=0, g=.17, mat='metal_peint', mort=(), graine=0):
    """Texte en traits plats, centré en c, regardant +Z ; h : hauteur des lettres ; mort : lettres tombées."""
    e = h / 6; q = _g(graine); n = len(t); L = n * 4.6 * e - 1.2 * e
    with F.la(c, r):
        for i, ch in enumerate(t):
            if i in mort: continue
            for x0, y0, x1, y1 in TR.get(ch, []):
                a = np.array((x0, y0), float) * e; b = np.array((x1, y1), float) * e; d = (b - a) / np.linalg.norm(b - a); w = np.array((-d[1], d[0])) * h * g / 2; a, b = a - d * h * g * .42, b + d * h * g * .42; o = np.array((-L / 2 + i * 4.6 * e, -h / 2)); F.quad(*[(*(p + o), .0) for p in (a - w, b - w, b + w, a + w)], mat, nuance(col, q.uniform(.86, 1.06)), lueur=lueur)
ROUILLE, SALE = '#7a4a38', '#6f6a66'
# ── ajouts pour les scènes du jeu ──
@meuble('propre', portee=60.)
def portique():
    """Portique de balançoire sans sièges : barre à 2,25 m, crochets à ±0,65 ± 0,24 (les sièges viennent du jeu)."""
    F = Forme(); B = '#5a4038'; [F.cyl((s * 1.6, 0, z), (s * 1.38, 2.3, 0), .06, n=7, mat='bois', col=B) for s in (-1, 1) for z in (-.7, .7)]; F.cyl((-1.7, 2.31, 0), (1.7, 2.31, 0), .06, n=8, mat='bois', col=B); [F.tube([(x + s * .24, 2.31, 0), (x + s * .24, 2.22, 0)], .016, 4, 'metal', '#5d5b58', bouts=False) for x in (-.65, .65) for s in (-1, 1)]; [F.solide((s * 1.5, 1.1, 0), (.24, 2.3, 1.3)) for s in (-1, 1)]; return F
@meuble('propre', portee=80.)
def stop_nu():
    """Panneau stop octogonal, rouillé, face +z."""
    F = Forme(); F.cyl((0, -.3, 0), (0, 2.5, 0), .032, n=6, mat='metal', col='#6a666a')
    with F.la((0, 2.35, .05), (4, 0, 22.5)): F.cyl((0, 0, 0), (0, 0, .02), .39, n=8, mat='metal_peint', col='#a59f96'); F.cyl((0, 0, .02), (0, 0, .026), .355, n=8, mat='metal_peint', col='#7a201e')
    ecrit(F, 'STOP', (0, 2.35, .09), .2, '#b5afa4', (4, 0, 0)); F.solide((0, 1.2, 0), (.12, 2.6, .12)); return F
@meuble(None, portee=30.)
def coffret_elec():
    """Coffret électrique mural ouvert : manettes, voyant rouge ; origine au centre du dos, face +z."""
    F = Forme(); F.boite((0, 0, .07), (.5, .72, .14), 'metal_peint', '#5f6668', .01); F.boite((0, 0, .142), (.42, .64, .01), 'metal_peint', '#23262a', 0); [F.boite((-.12 + .12 * i, .17 - .22 * j, .165), (.055, .1 , .05), 'plastique', '#17181b' if (i, j) != (1, 1) else '#7a1a16', 0, (24 if (i + j) % 2 else -24, 0, 0)) for i in range(3) for j in range(2)]; F.boite((0, -.22, .155), (.3, .1, .02), 'metal', '#8a7a3a', 0); F.boule((.16, .28, .15), .016, 6, 'uni', '#ff3a2a', lueur=.9); F.boite((-.4, 0, .28), (.32, .7, .02), 'metal_peint', '#5f6668', 0, (0, -58, 0)); [F.tube([(x, .36, .06), (x * 1.3, .9, .03), (x * 1.3, 1.75, .03)], .018, 5, 'plastique', '#1c1d20', bouts=False) for x in (-.12, 0, .14)]; return F
@meuble(None, portee=40.)
def rouleau_corde(r=.24, n=5):
    """Rouleau de corde posé à plat."""
    F = Forme(); [F.tube([(math.cos(a) * (r + .012 * (k % 2)), .02 + .026 * k, math.sin(a) * (r + .012 * (k % 2))) for a in np.linspace(0, 6.2832, 15)], .016, 5, 'paille', nuance('#7a6a4a', .85 + .06 * k), bouts=False) for k in range(n)]; F.tube([(r, .1, 0), (r + .12, .06, .1), (r + .2, .0, .02), (r + .24, -.24, .06)], .016, 5, 'paille', '#7a6a4a'); return F
@meuble('propre', portee=70.)
def vantail(l=1.8, h=3.15):
    """Vantail de grange en planches, gond à l'origine, vers +x."""
    F = Forme(); n = int(l / .22); [F.boite((l * (i + .5) / n, h / 2 + .03 * (i % 3), 0), (l / n - .012, h - .05 * (i % 2), .035), 'bois', nuance('#5a4a40', .84 + .09 * (i % 4)), 0, bois=1) for i in range(n)]; [F.boite((l / 2, y, .035), (l - .06, .16, .04), 'bois', '#46382f', 0, bois=0) for y in (.35, h - .4)]; F.boite((l / 2, h / 2, .035), (math.hypot(l, h - .8) * .98, .14, .035), 'bois', '#46382f', 0, (0, 0, math.degrees(math.atan2(h - .8, l))), bois=0); F.solide((l / 2, h / 2, 0), (l, h, .09)); return F
# ── route ──
@meuble('propre', portee=95.)
def poteau_elec(h=8.2, lampe=0):
    """Poteau de bois goudronné ; fils accrochés à h - .35, x = ±.75 et 0."""
    F = Forme(); F.cyl((0, -.5, 0), (0, h, 0), .15, .1, 7, 'ecorce', '#4a3d38'); F.boite((0, h - .5, 0), (1.9, .12, .12), 'bois', '#4a3d38', 0, bois=0); [F.cyl((x, h - .44, 0), (x, h - .28, 0), .045, .03, 5, 'faience', '#7a8a86') for x in (-.75, .0, .75)]; F.boite((.12, 2.2, 0), (.05, .3, .24), 'metal_peint', '#8a8a84', 0)
    if lampe: F.tube([(0, h - 1.6, .1), (0, h - 1.1, .7), (0, h - 1.1, 1.3)], .035, 5, 'metal', '#5a5866'); F.tour((0, h - 1.24, 1.35), [(.2, 0), (.06, .14), (0, .16)], 8, 'metal_peint', '#4a4d52'); F.boule((0, h - 1.24, 1.35), (.12, .07, .12), 6, 'uni', '#ffe2a8' if lampe > 1 else '#4a4a52', 1. if lampe > 1 else 0)
    F.solide((0, 1.2, 0), (.3, 2.6, .3)); return F
@meuble('propre', portee=80.)
def rail(l=4., tordu=0):
    """Glissière de sécurité sale ; face vers +Z."""
    F = Forme(); q = _g(int(tordu * 7)); [F.boite((x, .34, -.09), (.1, .8, .09), 'metal', '#55525a', 0, (0, 0, tordu * 14 * q.uniform(-1, 1))) for x in (-l / 2 + .5, l / 2 - .5)]; n = 4 if tordu else 1; X = np.linspace(-l / 2, l / 2, n + 1); dz = np.r_[0, q.uniform(-.35, .1, n - 1) * tordu, 0]; dy = np.r_[0, q.uniform(-.25, .1, n - 1) * tordu, 0]; pr = [(.44, 0), (.5, .05), (.57, 0), (.57, 0), (.64, .05), (.7, 0)]; V = [(x, y + b, z + a) for x, a, b in zip(X, dz, dy) for y, z in pr]; k = len(pr); T = [t for i in range(n) for j in range(k - 1) for a in (i * k + j,) for t in ((a, a + k, a + k + 1), (a, a + k + 1, a + 1))]; F.mail(V, T, 'metal', '#77747c' if not tordu else '#6d5f5a', lisse=False); F.mail(V, [t[::-1] for t in T], 'metal', '#55525a', lisse=False); F.solide((0, .4, 0), (l, 1., .16)); return F
@meuble(None, portee=60.)
def borne(): F = Forme(); F.boite((0, .45, 0), (.12, .95, .08), 'plastique', '#b9b4ac', .01, (3, 0, 2)); F.boite((.0, .8, .045), (.07, .14, .01), 'uni', '#8a3230', 0); return F
@meuble('propre', portee=95.)
def panneau_dir(textes='BOURG>,HOPITAL>', col='#c9c4b4', enc='#23252b', graine=0):
    """Panneau indicateur à flèches ; '>' à droite, '<' à gauche (vu de +Z)."""
    F = Forme(); q = _g(graine); T = textes.split(','); [F.cyl((x, -.2, -.05), (x, 1.5 + .42 * len(T), -.05), .035, n=5, mat='metal', col='#5f5c66') for x in (-.45, .45)]
    for i, t in enumerate(T):
        y = 1.55 + .42 * (len(T) - 1 - i); d = 1 if t[-1] == '>' else -1 if t[-1] == '<' else 0; w = t.strip('<>'); l = max(1.4, len(w) * .2 + .4)
        with F.la((0, y, 0), (0, q.uniform(-4, 4), q.uniform(-3, 3))): F.prisme([(-l / 2, -.17), (l / 2, -.17), (l / 2 + .2, 0), (l / 2, .17), (-l / 2, .17)] if d > 0 else [(-l / 2, -.17), (l / 2, -.17), (l / 2, .17), (-l / 2, .17), (-l / 2 - .2, 0)] if d < 0 else [(-l / 2, -.17), (l / 2, -.17), (l / 2, .17), (-l / 2, .17)], .03, 'metal_peint', nuance(col, q.uniform(.8, 1.)), 'z'); ecrit(F, w, (0, 0, .034), .2, enc)
    F.solide((0, 1., -.05), (1.1, 2., .12)); return F
@meuble('propre', portee=80.)
def panneau_nu(img='danger', h=2.2, inc=5, l=.75, trous=0):
    F = Forme()
    with F.la((0, 0, 0), (inc * .6, 0, inc)): F.cyl((0, -.2, 0), (0, h, 0), .035, n=5, mat='metal', col='#5f5c66'); F.boite((0, h - .32, .04), (l + .04, l + .04, .02), 'metal_peint', '#8a867e', 0); F.panneau_image((0, h - .32, .054), l, l, img)
    F.solide((0, 1., 0), (.14, 2., .14)); return F
@meuble('propre', portee=95.)
def panneau_lieu(t='LE BOURG', l=2.4, col='#c9c4b4', barre=0):
    """Panneau d'entrée d'agglomération."""
    F = Forme()
    with F.la((0, 0, 0), (0, 0, 2.5)): [F.cyl((x, -.2, -.04), (x, 1.9, -.04), .04, n=5, mat='metal', col='#5f5c66') for x in (-l * .36, l * .36)]; F.boite((0, 1.55, 0), (l, .62, .04), 'metal_peint', '#7a2a2c', .01); F.boite((0, 1.55, .012), (l - .1, .52, .03), 'metal_peint', col, 0); ecrit(F, t, (0, 1.55, .03), .26, '#23252b'); barre and F.quad((-l * .45, 1.32, .035), (-l * .43, 1.28, .035), (l * .45, 1.78, .035), (l * .43, 1.82, .035), 'uni', '#7a1c1c')
    F.solide((0, 1., -.04), (l * .8, 2., .1)); return F
@meuble('propre', portee=90.)
def abribus():
    """Abribus vitré, ouvert vers +Z, banc et affiche."""
    F = Forme(); c = '#3a4046'; [F.boite((x, 1.15, z), (.07, 2.3, .07), 'metal_peint', c, 0) for x in (-1.6, 1.6) for z in (-.6, .5)]; F.boite((0, 2.34, -.02), (3.6, .1, 1.5), 'metal_peint', c, .02); F.boite((0, 1.2, -.62), (3.1, 1.7, .012), VERRE, '#9ab4bc', 0); F.boite((-1.6, 1.2, -.05), (.012, 1.7, 1.), VERRE, '#9ab4bc', 0); F.boite((1.6, 1.15, -.05), (.08, 1.9, .95), 'metal_peint', '#2a2d33', .01); F.panneau_image((1.555, 1.2, -.05), .85, 1.25, 'disparu', -90); [F.boite((-.2, .46, z), (2.2, .04, .14), 'bois', '#6a5a4c', 0, bois=0) for z in (-.42, -.24)]; [F.boite((x, .23, -.33), (.06, .46, .3), 'metal_peint', c, 0) for x in (-1.1, .7)]; F.boite((0, 2.1, .52), (1.1, .24, .03), 'metal_peint', '#c9b98a', 0); ecrit(F, 'ARRET', (0, 2.1, .537), .14, '#23252b')
    F.solide((0, 1.2, -.62), (3.3, 2.4, .1)); [F.solide((s * 1.6, 1.2, -.05), (.1, 2.4, 1.1)) for s in (-1, 1)]; F.solide((-.2, .3, -.34), (2.2, .4, .4)); return F
@meuble('propre', portee=95.)
def epave(col='#6d5a50', graine=0, pose=0):
    """Carcasse de voiture brûlée ou rouillée, sans vitres ni roues, très légère."""
    F = Forme(); q = _g(graine); c2 = nuance(col, .55); F.boite((0, .5, 0), (1.72, .5, 4.1), 'metal', col, .05, decoupe=0); F.boite((0, .82, 1.45), (1.6, .14, 1.15), 'metal', nuance(col, 1.1), .04, (q.uniform(-3, 5), 0, 0)); F.boite((0, .82, -1.6), (1.58, .14, .85), 'metal', nuance(col, .9), .04); F.boite((0, 1.42, -.35), (1.42, .07, 1.7), 'metal', nuance(col, .95), .03, (0, 0, q.uniform(-3, 3))); [F.tube([(s * .8, .76, .85), (s * .69, 1.4, .45)], .04, 4, 'metal', col) for s in (-1, 1)]; [F.tube([(s * .8, .76, z), (s * .69, 1.4, z * .9)], .045, 4, 'metal', col) for s in (-1, 1) for z in (-.45, -1.3)]; F.boite((0, .84, -.35), (1.5, .1, 2.2), 'uni', '#17151a', 0); [F.boite((s * .4, 1.02, -.2), (.44, .5, .12), 'tissu', '#2a2426', .03, (-14, 0, 0)) for s in (-1, 1)]
    [F.cyl((s * .62, .3, z), (s * .86, .3, z), .3, .3, 9, 'plastique' if q.random() < .5 else 'metal', '#1d1b20' if q.random() < .5 else c2) for s in (-1, 1) for z in (-1.35, 1.35) if q.random() < .8]; [F.boite((s * .55, .58, 2.06), (.3, .16, .04), 'uni', '#23202a', .01) for s in (-1, 1)]; F.solide((0, .55, 0), (1.75, 1., 4.15)); F.solide((0, 1.2, -.35), (1.5, .6, 1.9)); return F
@meuble('propre', portee=95.)
def pile_epaves(n=3, graine=0):
    F = Forme(); q = _g(graine + 3)
    for i in range(n):
        c = ('#6d4a3c', '#59565c', '#7a5a40', '#4a5a5c', '#7a3a34')[q.integers(5)]
        with F.la((q.uniform(-.15, .15), i * .86, q.uniform(-.2, .2)), (q.uniform(-2, 2), q.uniform(-9, 9), q.uniform(-3, 3))): F.boite((0, .32, 0), (1.72, .56, 4.1), 'metal', c, .05); F.boite((0, .7, -.35), (1.46, .26, 1.9), 'metal', nuance(c, .7), .05); F.boite((0, .72, -.35), (1.5, .12, 1.7), 'uni', '#121016', 0); [F.boite((s * .5, .36, 2.06), (.3, .14, .03), 'uni', '#8a8478' if q.random() < .5 else '#1a1820', 0) for s in (-1, 1)]
    F.solide((0, n * .43, 0), (1.8, n * .86 + .1, 4.2)); return F
@meuble('propre', portee=40.)
def pneus(n=4, graine=0): F = Forme(); q = _g(graine); [F.tour((q.uniform(-.05, .05), i * .2, q.uniform(-.05, .05)), [(.2, .02), (.3, 0), (.34, .06), (.34, .14), (.3, .2), (.2, .18)], 10, 'plastique', nuance('#26242a', q.uniform(.8, 1.3))) for i in range(n)]; F.solide((0, n * .1, 0), (.6, n * .2, .6)); return F
# ── poste, station ──
@meuble('propre', portee=80.)
def pompe_essence(num=1):
    F = Forme(); F.boite((0, .06, 0), (.9, .12, .6), 'beton', '#6f6c70', .02); F.boite((0, .85, 0), (.62, 1.5, .4), 'metal_peint', '#8a3a34', .03); F.boite((0, 1.3, .205), (.46, .36, .02), 'uni', '#14181a', 0); ecrit(F, 'VIDE', (0, 1.32, .22), .13, '#9ab88a'); F.boite((0, 1.72, 0), (.7, .24, .44), 'metal_peint', '#b9b4a6', .02); F.boite((0, .8, .205), (.5, .5, .02), 'metal_peint', '#a9a49a', 0); F.tube([(.32, 1.1, 0), (.5, .9, .05), (.48, .35, .1), (.38, .25, .12), (.36, .8, .1)], .022, 5, 'plastique', '#1a181e'); F.solide((0, .9, 0), (.8, 1.8, .5)); return F
@meuble(None, portee=22.)
def rayon_vide(l=1.8, h=1.7, graine=0, plein=.4, dos=1):
    """Rayon de magasin pillé ; boîtes et bouteilles éparses."""
    F = Forme(); q = _g(graine); c = '#8a877c'; [F.boite((x, h / 2, 0), (.04, h, .42), 'metal_peint', c, 0) for x in (-l / 2, l / 2)]; dos and F.boite((0, h / 2, -.19), (l, h, .02), 'metal_peint', nuance(c, .8), 0)
    for i, y in enumerate((.12, .55, .98, 1.4)):
        if y > h: break
        F.boite((0, y, 0), (l - .02, .03, .4), 'metal_peint', nuance(c, 1.05), 0, (0, 0, q.uniform(-2, 2) * (i == 2)))
        for x in np.arange(-l / 2 + .12, l / 2 - .1, .16):
            if q.random() < plein: k = q.integers(3); col = ('#8a4a3e', '#a08a5a', '#56705e', '#5a6478', '#9a9488', '#6a4a5a')[q.integers(6)]; z = q.uniform(-.06, .12); F.boite((x, y + .1, z), (.1, .17, .07), 'papier', col, 0, q.uniform(-25, 25)) if k else F.cyl((x, y + .015, z), (x, y + .13, z), .042, n=6, mat='metal', col=col)
    F.solide((0, h / 2, 0), (l, h, .42)); return F
F_['rayon_vide'] = F_['rayon_vide'][:1] + ('propre',) + F_['rayon_vide'][2:]
@meuble('propre', portee=30.)
def pont_lift(): F = Forme(); [(F.boite((s * 1.45, 1.35, 0), (.28, 2.7, .3), 'metal_peint', '#6a5a2e', .02), F.boite((s * .95, 1.5, .5), (.9, .1, .12), 'metal', '#5f5c66', .01, s * 34), F.boite((s * .95, 1.5, -.5), (.9, .1, .12), 'metal', '#5f5c66', .01, -s * 34), F.solide((s * 1.45, 1.35, 0), (.32, 2.7, .34))) for s in (-1, 1)]; F.boite((0, 2.72, 0), (3.2, .1, .22), 'metal_peint', '#6a5a2e', .01); return F
# ── ferme et champs ──
@meuble(None, False, portee=34.)
def mais(graine=0, l=2., p=1., n=7, h=2.45):
    """Module de maïs sec : l × p, sans collision mais opaque à l'œil."""
    F = Forme(); q = _g(graine); V, T, C, S = [], [], [], []
    def aj(v, c, s, t=(0, 1, 2)): k = len(V); V.extend(v); C.extend(c); S.extend(s); T.append(tuple(k + i for i in t)); T.append(tuple(k + i for i in t[::-1]))
    for i in range(n):
        x, z = -l / 2 + l * (i + .5) / n + q.uniform(-.1, .1), q.uniform(-.36, .36) * p; H = h * q.uniform(.82, 1.1); c = np.array(coul(('#8a7a48', '#7a7448', '#6a6a40', '#96824e')[q.integers(4)]), float); a = q.uniform(0, 3.14); dx, dz = math.cos(a) * .035, math.sin(a) * .035; tx, tz = q.uniform(-.14, .14, 2); aj([(x - dx, -.05, z - dz), (x + dx, -.05, z + dz), (x + tx, H, z + tz)], [c * .45, c * .45, c * 1.15], [0, 0, 60])
        for j in range(4): y = H * (.22 + .19 * j); b = q.uniform(0, 6.28); L = q.uniform(.5, .85); u = np.array((math.cos(b), 0, math.sin(b))); s = np.array((-u[2], 0, u[0])) * .055; p0 = np.array((x + tx * y / H, y, z + tz * y / H)); m_ = p0 + u * L * .5 + (0, .2, 0); e = p0 + u * L + (0, -.22 - .1 * j, 0); aj([p0, m_ - s, m_ + s], [c * .6, c, c], [20, 40, 40]); aj([m_ - s, e, m_ + s], [c, c * .8, c], [40, 60, 40])
    V = np.array(V); F.brut(V, np.tile((0, .8, .6), (len(V), 1)), V[:, :2], T, 'feuille', np.clip(np.array(C), 0, 255), .02, S); return F
@meuble('propre', portee=110.)
def silo(h=9.5, r=2.3):
    F = Forme(); F.cyl((0, 0, 0), (0, h, 0), r, n=16, mat='metal', col='#7d7a7c', bouts=False); F.tour((0, h, 0), [(r + .1, 0), (r * .5, 1.1), (0, 1.5)], 16, 'metal', '#6a5a52'); [F.cyl((0, y, 0), (0, y + .1, 0), r + .05, n=16, mat='metal', col='#5f5a5c', bouts=False) for y in np.arange(1.2, h, 1.6)]; [F.boite((x, h / 2, r + .12), (.05, h, .05), 'metal', ROUILLE, 0) for x in (-.22, .22)]; [F.boite((0, y, r + .12), (.44, .04, .04), 'metal', ROUILLE, 0) for y in np.arange(.5, h, .5)]; F.quad((-1.5, 2.2, r * .92), (-.6, 1.1, r * 1.015), (-.4, 4.6, r * 1.03), (-1.2, 5.4, r * .97), 'metal', ROUILLE); F.solide((0, h / 2, 0), (r * 1.42, h, r * 1.95)); F.solide((0, h / 2, 0), (r * 1.95, h, r * 1.42)); return F
@meuble('propre', portee=95.)
def tracteur(col='#7a3a30'):
    F = Forme(); F.boite((0, 1.05, .9), (.72, .62, 1.9), 'metal_peint', col, .06); F.boite((0, 1.05, 1.88), (.6, .5, .06), 'metal', '#3a383e', .01); F.boite((0, .8, -.5), (.8, .5, 1.3), 'metal', '#3a383e', .04); F.boite((0, 1.3, -.75), (.5, .1, .5), 'cuir', '#2a2628', .04); F.boite((0, 1.58, -.98), (.5, .46, .1), 'cuir', '#2a2628', .04); F.cyl((.22, 1.3, 1.3), (.22, 2.1, 1.3), .04, n=6, mat='metal', col=ROUILLE); F.tube([(0, 1.3, -.02), (0, 1.62, -.24)], .025, 5, 'metal', '#2a2830'); F.cyl((0, 1.6, -.28), (0, 1.63, -.24), .19, n=9, mat='plastique', col='#1c1a20')
    [(F.cyl((s * .5, .78, -.75), (s * .92, .78, -.75), .78, n=14, mat='plastique', col='#1f1d22', biseau=.08), F.cyl((s * .9, .78, -.75), (s * .94, .78, -.75), .4, n=10, mat='metal_peint', col='#a08a4a'), F.cyl((s * .4, .42, 1.45), (s * .64, .42, 1.45), .42, n=11, mat='plastique', col='#1f1d22', biseau=.05), F.boite((s * .72, 1.62, -.75), (.46, .06, 1.2), 'metal_peint', col, .02), F.boite((s * .3, 1.15, 1.93), (.14, .14, .04), 'uni', '#c9c0a4', .01)) for s in (-1, 1)]; [F.boite((s * .5, 2., z), (.05, 1.1, .05), 'metal', '#3a383e', 0) for s in (-1, 1) for z in (-1.15, -.05)]; F.boite((0, 2.56, -.6), (1.2, .06, 1.4), 'metal_peint', nuance(col, .8), .02, (0, 0, 2)); F.solide((0, .9, .2), (1.3, 1.8, 3.6)); return F
# ── cimetière, calvaire ──
@meuble('propre', portee=60.)
def croix_tombe(graine=0, h=1.1): F = Forme(); q = _g(graine); f = 'metal' if graine % 2 else 'pierre'; c = '#4a4650' if graine % 2 else '#7f7a80'; e = .07 if graine % 2 else .14; [None for _ in [0]]; A = F.la((0, 0, 0), (q.uniform(-9, 9), 0, q.uniform(-9, 9))); A.__enter__(); F.boite((0, h / 2, 0), (e, h, e), f, c, .01); F.boite((0, h * .72, 0), (h * .55, e, e), f, c, .01); A.__exit__(); F.boite((0, .06, .75), (.8, .14, 1.7), 'pierre', nuance('#6a6668', q.uniform(.8, 1.1)), .03, (0, 0, q.uniform(-3, 3))); F.solide((0, .3, .1), (.7, .7, .3)); return F
@meuble('propre', portee=90.)
def calvaire(): F = Forme(); [F.boite((0, .16 + i * .3, 0), (2.4 - i * .7, .32, 2.4 - i * .7), 'pierre', nuance('#6f6a70', 1 - .06 * i), .04) for i in range(3)]; F.boite((0, 2.7, 0), (.24, 3.8, .24), 'pierre', '#7a747a', .03); F.boite((0, 3.75, 0), (1.7, .22, .22), 'pierre', '#7a747a', .03); F.boite((0, 3.3, .14), (.2, 1.1, .12), 'metal', '#3f3a3e', .03); F.boite((0, 3.8, .15), (1.2, .1, .08), 'metal', '#3f3a3e', .03, (0, 0, 3)); F.boule((.05, 4., .18), (.1, .13, .1), 7, 'metal', '#3f3a3e'); F.solide((0, .5, 0), (2.4, 1., 2.4)); F.solide((0, 2., 0), (.4, 4., .4)); return F
# ── camp militaire, radio, chantier ──
@meuble('propre', portee=95.)
def tente_mil(l=5., p=4., col='#4a4e3a'):
    """Tente militaire ouverte aux deux bouts (axe Z), on y entre."""
    F = Forme(); h, b = 2.5, 1.35; P = [(-l / 2, 0), (-l / 2, b), (0, h), (l / 2, b), (l / 2, 0)]; n = 5; Z = np.linspace(-p / 2, p / 2, n); c = np.array(coul(col), float)
    V = [(x, y - (.09 * math.sin(math.pi * (k % (n - 1)) * .999) if 0 < i < 4 and 0 < k < n - 1 else 0), z) for k, z in enumerate(Z) for i, (x, y) in enumerate(P)]; T = [t for k in range(n - 1) for i in range(4) for a in (k * 5 + i,) for t in ((a, a + 5, a + 6), (a, a + 6, a + 1))]; F.mail(V, T, 'tissu', c, lisse=False); F.mail(V, [t[::-1] for t in T], 'tissu', c * .55, lisse=False); [F.mail([(s * l / 2, 0, z), (s * l / 2, b, z), (0, h, z), (s * .75, 0, z), (s * .5, 2., z)], [(0, 1, 4), (1, 2, 4), (0, 4, 3), (4, 1, 0), (4, 2, 1), (3, 4, 0)], 'tissu', c * .8, lisse=False) for s in (-1, 1) for z in (-p / 2, p / 2)]; [F.cyl((0, 0, z), (0, h, z), .04, n=5, mat='bois', col='#5a4a3e') for z in (-p / 2 + .1, p / 2 - .1)]
    [F.tube([(s * l / 2, b, z), (s * (l / 2 + 1.1), 0, z)], .01, 3, 'tissu', '#8a8474', bouts=False) for s in (-1, 1) for z in Z[::2]]; [F.solide((s * l / 2, .7, 0), (.1, 1.5, p)) for s in (-1, 1)]; [F.solide((s * (l / 2 - .75), .9, z), (1.4, 1.8, .06)) for s in (-1, 1) for z in (-p / 2, p / 2)]; return F
@meuble('propre', portee=60.)
def barbele(l=4., graine=0):
    """Rouleau de barbelés sur chevalets."""
    F = Forme(); q = _g(graine); t = np.linspace(0, 1, 46); F.tube(np.stack([-l / 2 + l * t, .45 + .42 * np.sin(t * 6.283 * 7), .42 * np.cos(t * 6.283 * 7)], 1), .012, 3, 'metal', '#5f5556', bouts=False); [F.boite((x, .5, 0), (.07, 1.35, .07), 'bois', '#5a4a3e', 0, (a, 0, 0), bois=1) for x in (-l / 2 + .2, l / 2 - .2) for a in (32, -32)]; F.solide((0, .5, 0), (l, 1.1, .7)); return F
@meuble('propre', portee=50.)
def sacs_sable(l=2.4, n=3, graine=0): F = Forme(); q = _g(graine); k = int(l / .6); [F.boule((-l / 2 + .3 + (i + .5 * (j % 2)) * l / k, .1 + j * .19, q.uniform(-.04, .04)), (.33, .13, .2), 6, 'tissu', nuance('#6f6650', q.uniform(.8, 1.12))) for j in range(n) for i in range(k - j % 2)]; F.solide((0, n * .1, 0), (l, n * .2 + .06, .4)); return F
@meuble('propre', portee=140.)
def pylone_radio(h=27., b=1.5):
    """Pylône treillis haubané, feu rouge éteint au sommet."""
    F = Forme(); n = 9; Y = np.linspace(0, h, n + 1); w = lambda y: b * (1 - .72 * y / h); C = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
    for i in range(n):
        a, c = Y[i], Y[i + 1]; [F.tube([(x * w(a), a, z * w(a)), (x * w(c), c, z * w(c))], .05, 4, 'metal', '#6a4a44' if i % 2 else '#77727a', bouts=False) for x, z in C]
        for k in range(4): p, q = C[k], C[(k + 1) % 4]; F.tube([(p[0] * w(a), a, p[1] * w(a)), (q[0] * w(c), c, q[1] * w(c))], .025, 3, 'metal', '#5f5a62', bouts=False); F.tube([(p[0] * w(c), c, p[1] * w(c)), (q[0] * w(c), c, q[1] * w(c))], .025, 3, 'metal', '#5f5a62', bouts=False)
    F.cyl((0, h, 0), (0, h + 4, 0), .05, .02, 5, 'metal', '#77727a'); F.boule((0, h + .3, 0), .22, 8, 'uni', '#c22a22', lueur=.7); [F.tour((s * .5, y, .4), [(.02, 0), (.5, .16), (.56, .24)], 10, 'metal', '#8a8688') for s, y in ((1, h * .7), (-1, h * .82))]; [F.tube([(x * w(h * .8), h * .8, z * w(h * .8)), (x * 9.5, -.4, z * 9.5)], .018, 3, 'metal', '#4a474e', bouts=False) for x, z in C]; F.solide((0, 2, 0), (b * 2.1, 4, b * 2.1)); return F
@meuble('propre', portee=100.)
def pelleteuse(col='#8a6a2e'):
    F = Forme(); [F.boite((s * .95, .42, 0), (.5, .8, 3.2), 'metal', '#2a282e', .14) for s in (-1, 1)]; F.boite((0, .95, 0), (1.5, .3, 1.8), 'metal', '#3a383e', .03)
    with F.la((0, 1.1, 0), 24): F.boite((0, .6, -.55), (2.2, 1., 2.), 'metal_peint', col, .06); F.boite((-.6, 1.1, .75), (.95, 1.9, 1.3), 'metal_peint', nuance(col, .85), .04); F.boite((-.6, 1.4, .8), (1., .95, 1.1), 'uni', '#15171c', .01); F.boite((.5, 1.7, 1.9), (.3, .42, 3.), 'metal_peint', col, .03, (-38, 0, 0)); F.boite((.5, 1.75, 4.), (.26, .34, 2.3), 'metal_peint', col, .03, (52, 0, 0)); F.boite((.5, .35, 4.6), (.8, .7, .6), 'metal', '#4a4448', .04, (20, 0, 0)); [F.boite((.5 + x, -.1, 4.86), (.09, .3, .08), 'metal', '#6a6468', 0) for x in (-.3, 0, .3)]
    F.solide((0, .9, 0), (2.5, 1.8, 3.4)); F.solide((2., 1.2, 4.6), (1.2, 2.4, 1.6)); return F
@meuble('propre', portee=60.)
def parpaings(n=3, graine=0): F = Forme(); q = _g(graine); [F.boite((-.55 + i * .55 + q.uniform(-.03, .03), .11 + j * .21, q.uniform(-.04, .04)), (.5, .2, .8), 'beton', nuance('#7a777a', q.uniform(.85, 1.1)), .012, q.uniform(-3, 3)) for j in range(n) for i in range(3 - (j == n - 1))]; F.solide((0, n * .1, 0), (1.7, n * .21, .85)); return F
@meuble('propre', portee=70.)
def betonniere(): F = Forme(); [F.tube([(s * .5, 0, -.4), (s * .42, .9, 0), (s * .5, 0, .5)], .035, 5, 'metal', '#7a4a2e') for s in (-1, 1)]; A = F.la((0, 1., .05), (42, 0, 0)); A.__enter__(); F.tour((0, -.4, 0), [(.2, 0), (.46, .16), (.48, .5), (.27, .92), (.29, .96)], 12, 'metal', '#8a6a3a'); A.__exit__(); F.solide((0, .6, 0), (1., 1.3, 1.)); return F
@meuble('propre', portee=100.)
def caravane(col='#a9a294'):
    """Caravane affaissée, porte ouverte côté +X."""
    F = Forme(); q = '#6d5a52'; F.boite((0, 1.35, 0), (2.2, 1.9, 4.6), 'metal_peint', col, .22); F.boite((0, 1.0, 0), (2.215, .22, 4.62), 'metal_peint', q, .05); F.boite((1.1, 1.3, -.6), (.03, 1.65, .72), 'uni', '#0c0a0d', 0); [F.boite((s * 1.105, 1.62, z), (.02, .5, 1.), 'uni', '#141218', 0) for s, z in ((1, 1.1), (-1, .9), (-1, -1.1))]; F.boite((0, 1.6, 2.3), (1.5, .55, .02), 'uni', '#141218', 0)
    with F.la((1.13, 1.3, -.96), 112): F.boite((0, 0, .36), (.04, 1.62, .72), 'metal_peint', nuance(col, .85), .01)
    [F.cyl((s * .9, .3, -.2), (s * 1.08, .3, -.2), .3, n=10, mat='plastique', col='#1f1d22') for s in (-1, 1)]; F.tube([(0, .4, 2.2), (0, .38, 3.2)], .05, 5, 'metal', '#4a474e'); F.boite((1.4, .16, -.6), (.5, .3, .7), 'bois', '#5a4a40', .02); F.quad((.1, .7, 2.315), (.9, .5, 2.315), (.95, .9, 2.315), (.2, 1.25, 2.315), 'metal', ROUILLE); F.solide((0, 1.3, 0), (2.2, 2.6, 4.6)); return F
# ── jeux ──
@meuble('propre', portee=80.)
def manege():
    """Tourniquet rouillé."""
    F = Forme(); F.cyl((0, .22, 0), (0, .3, 0), 1.5, n=16, mat='bois', col='#5a4a44'); F.cyl((0, 0, 0), (0, 1.15, 0), .07, n=6, mat='metal', col=ROUILLE); [(F.tube([(0, .95, 0), (math.cos(a) * .8, .98, math.sin(a) * .8), (math.cos(a) * 1.38, .3, math.sin(a) * 1.38)], .025, 5, 'metal', ('#7a3a34', '#4a5a6a', '#8a7a3e')[i % 3]), F.boite((math.cos(a + .5) * 1.1, .42, math.sin(a + .5) * 1.1), (.34, .05, .3), 'bois', '#6a3a34', .01, -math.degrees(a + .5))) for i, a in enumerate(np.arange(6) * 1.047)]; F.tour((0, 1.13, 0), [(.0, 0), (.12, .03), (0, .1)], 7, 'metal', '#7a3a34'); F.solide((0, .5, 0), (2., 1., 2.)); return F
@meuble('propre', portee=80.)
def toboggan(col='#7a3e36'): F = Forme(); [F.tube([(s * .25, 0, -1.5), (s * .25, 2.1, -1.05), (s * .25, 2.7, -1.05)], .03, 5, 'metal', ROUILLE) for s in (-1, 1)]; [F.boite((0, .3 + i * .36, -1.45 + i * .078), (.5, .04, .14), 'metal', '#5f5a5c', 0) for i in range(5)]; F.boite((0, 1.85, -.75), (.56, .05, .7), 'metal', '#6a6468', .01); F.boite((0, 1.02, .85), (.5, .04, 3.1), 'metal', '#7f7a80', .0, (31, 0, 0)); [F.boite((s * .27, 1.12, .85), (.04, .2, 3.1), 'metal_peint', col, .01, (31, 0, 0)) for s in (-1, 1)]; [F.boite((s * .24, .5, .9), (.05, 1., .05), 'metal', ROUILLE, 0) for s in (-1, 1)]; F.solide((0, 1., -.9), (.6, 2., 1.3)); F.solide((0, .6, 1.), (.6, 1.2, 2.2)); return F
@meuble('propre', portee=70.)
def cheval_ressort(col='#6a4a5a'): F = Forme(); F.tube([(math.cos(a) * .12, a * .035, math.sin(a) * .12) for a in np.linspace(0, 12, 16)], .02, 4, 'metal', '#4a474e'); F.boite((0, .62, 0), (.22, .34, .8), 'metal_peint', col, .06); F.boite((0, .95, .36), (.2, .5, .22), 'metal_peint', col, .05, (24, 0, 0)); F.boite((0, 1.14, .5), (.18, .2, .36), 'metal_peint', nuance(col, 1.1), .05, (10, 0, 0)); [F.boule((s * .1, 1.18, .54), .03, 5, 'uni', '#0e0c10') for s in (-1, 1)]; F.cyl((-.28, .95, .28), (.28, .95, .28), .02, n=5, mat='metal', col=ROUILLE); F.solide((0, .6, 0), (.4, 1.2, .9)); return F
# ── barrières de mission ──
@meuble('propre', portee=95.)
def barriere_chaine(l=4., t='INTERDIT', graine=0):
    """Barrière métallique fermée par une chaîne, panneau ; face vers +Z."""
    F = Forme(); c = '#7a6a5c'; [F.boite((s * l / 2, .8, 0), (.2, 1.9, .2), 'bois', '#4a3d38', .02, (0, 0, s * 2), bois=1) for s in (-1, 1)]; [F.cyl((-l / 2, y, 0), (l / 2, y, 0), .045, n=6, mat='metal', col=c) for y in (.45, .85, 1.25)]; [F.boite((x, .85, 0), (.05, .84, .05), 'metal', c, 0) for x in np.linspace(-l / 2 + .4, l / 2 - .4, 5)]; [F.tube([(x, y, .07), (x + .22, y - .16, .1), (x + .45, y + .02, .07)], .026, 5, 'metal', '#5a565c') for x, y in ((-l / 2 + .02, 1.05), (-l / 2 + .05, .8), (l / 2 - .5, 1.))]; F.boite((0, 1.02, .07), (1.7, .56, .03), 'metal_peint', '#b9a03e', .01, (0, 0, 3)); ecrit(F, t, (0, 1.02, .09), .2, '#1c1a1e', (0, 0, 3)); F.solide((0, .9, 0), (l + .2, 1.9, .2)); return F
@meuble('propre', portee=95.)
def grillage_nu(l=3., h=2.2, troue=0):
    """Panneau de grillage losangé rouillé."""
    F = Forme(); [F.boite((s * l / 2, h / 2, 0), (.06, h + .1, .06), 'metal', '#5f585a', 0) for s in (-1, 1)]; F.tube([(-l / 2, h, 0), (l / 2, h, 0)], .02, 4, 'metal', '#5f585a', bouts=False); n = int(l / .3)
    for s in (-1, 1): [F.quad((x - .006, 0, .002 * s), (x + .006, 0, .002 * s), (x + s * h + .006, h, .002 * s), (x + s * h - .006, h, .002 * s), 'metal', '#6a6466', double=True) for x in np.linspace(-l / 2, l / 2, n) if abs(x + s * h) <= l / 2 + .02]; [F.quad((x - .006, 0, 0), (x + .006, 0, 0), (x + .006, h, 0), (x - .006, h, 0), 'metal', '#6a6466', double=True) for x in np.linspace(-l / 2, l / 2, n * (s > 0))]
    F.solide((0, h / 2, 0), (l, h, .1)); return F
# ── arbres légers de nuit : silhouettes nettes, 150 à 300 triangles ──
@meuble('propre', portee=95.)
def pin(h=9., col='#2c4038', graine=0, neige=0., bas=.2):
    """Grand sapin sombre à branches tombantes, plus haut et plus maigre que sapin_plie."""
    F = Forme(); q = _g(graine + 31); F.cyl((0, -.5, 0), (0, h * .9, 0), .026 * h, .006 * h, 6, 'ecorce', '#40332f', bouts=False); n = 6; m = 7; ca = np.array(coul(col), float); cn = np.array(coul('#aab4cc'), float)
    for i in range(n):
        t = i / (n - 1); y = h * (bas + (.92 - bas) * t ** .92); R = h * .2 * (1 - t) ** .75 + .16; hc = h * .13 * (1.15 - .4 * t); a0 = q.uniform(0, 6); k = 2 * m; w = q.uniform(.78, 1.12, k); V = [(0, y + hc, 0)] + [(math.cos(a0 + j * math.pi / m) * R * w[j] * (1 if j % 2 == 0 else .6), y - R * (.42 if j % 2 == 0 else .1), math.sin(a0 + j * math.pi / m) * R * w[j] * (1 if j % 2 == 0 else .6)) for j in range(k)] + [(0, y - R * .05, 0)]; T = [(0, 1 + (j + 1) % k, 1 + j) for j in range(k)] + [(1 + j, 1 + (j + 1) % k, k + 1) for j in range(k)]; hc_ = ca * (1 - .65 * neige) + cn * .65 * neige; F.mail(V, T, 'feuille', np.clip(np.array([hc_ * 1.05] + [(hc_ if neige else ca) * q.uniform(.85, 1.15) if j % 2 == 0 else ca * .66 for j in range(k)] + [ca * .3]), 0, 255), lisse=False, souple=int(4 + 22 * t))
    F.solide((0, .9, 0), (.045 * h, 2.4, .045 * h)); return F
@meuble('propre', portee=95.)
def nu(h=7., col='#453c40', graine=0, neige=0):
    """Arbre mort tordu, branches griffues, léger."""
    F = Forme(); q = _g(graine + 77); P_ = [np.array([0, -.4, 0.])]; d = np.array([q.normal(0, .12), 1., q.normal(0, .12)])
    for _ in range(5): d = d + q.normal(0, .2, 3); d[1] = max(d[1], .5); d /= np.linalg.norm(d); P_.append(P_[-1] + d * h * .16)
    F.tube(P_, np.linspace(.036 * h, .011 * h, 6), 6, 'ecorce', col, bouts=False)
    for i in (2, 2, 3, 3, 4, 4, 5, 5):
        a = q.uniform(0, 6.28); d = np.array([math.cos(a), q.uniform(.1, .8), math.sin(a)]); d /= np.linalg.norm(d); L = h * q.uniform(.22, .4); p = P_[i]; b = p + d * L * .5 + (0, .05 * h * q.uniform(-1, 1), 0); c = b + (d + q.normal(0, .45, 3)) * L * .45; F.tube([p, b, c], [.014 * h, .008 * h, .001 * h], 4, 'ecorce', col, bouts=False, souple=[0, 10, 24]); e = d + q.normal(0, .9, 3); e /= np.linalg.norm(e); F.tube([b, b + e * L * .5], [.006 * h, .001 * h], 3, 'ecorce', col, bouts=False, souple=[10, 28])
    F.solide((0, .9, 0), (.06 * h, 2.4, .06 * h)); return F
@meuble('propre', portee=95.)
def chene(h=7., col='#4a4630', graine=0):
    """Vieux chêne noueux : grosses branches et quelques paquets de feuilles sèches déchirées."""
    F = Forme(); q = _g(graine + 5); P_ = [np.array([0, -.4, 0.])]; d = np.array([q.normal(0, .08), 1., q.normal(0, .08)])
    for _ in range(4): d = d + q.normal(0, .16, 3); d[1] = max(d[1], .6); d /= np.linalg.norm(d); P_.append(P_[-1] + d * h * .15)
    F.tube(P_, np.array([.062, .044, .036, .026, .014]) * h, 7, 'ecorce', '#3f3634', bouts=False); B = []
    for i in range(9):
        a = i * 2.4 + q.uniform(-.4, .4); p = P_[2 + i % 3]; d = np.array([math.cos(a), q.uniform(.25, .95), math.sin(a)]); d /= np.linalg.norm(d); L = h * q.uniform(.26, .42); b = p + d * L * .5 + (0, -.03 * h, 0); c = b + (d + q.normal(0, .35, 3)) * L * .5; F.tube([p, b, c], [.019 * h, .011 * h, .002 * h], 4, 'ecorce', '#3f3634', bouts=False, souple=[0, 8, 22]); B += [b, c, c]
    for b in B:
        for _ in range(3):  # lambeaux de feuillage : losanges pliés, tournés au hasard
            r = h * q.uniform(.05, .1); o = b + q.normal(0, .045 * h, 3); u = q.normal(0, 1, 3); u /= np.linalg.norm(u); v = np.cross(u, q.normal(0, 1, 3)); v /= np.linalg.norm(v); F.quad(o - u * r, o - v * r * .55, o + u * r * 1.15, o + v * r * .5, 'feuille', nuance(col, q.uniform(.7, 1.15)), double=True)
    F.solide((0, .9, 0), (.1 * h, 2.4, .1 * h)); return F
@meuble(None, portee=95.)
def lointain(h=10., col='#26352f', graine=0, neige=0.):
    """Sapin des versants : une cinquantaine de triangles."""
    F = Forme(); q = _g(graine + 9); F.cyl((0, -1.6, 0), (0, h * .4, 0), .02 * h, .015 * h, 4, 'ecorce', '#332a28', bouts=False); ca = np.array(coul(col), float); cn = np.array(coul('#9aa4bc'), float); m = 6
    for y0, y1, R in ((.12, .56, .2), (.36, .8, .15), (.62, 1.05, .09)): a0 = q.uniform(0, 6); c = ca * (1 - .55 * neige) + cn * .55 * neige; F.mail([(0, y1 * h, 0)] + [(math.cos(a0 + j * 6.283 / m) * R * h * q.uniform(.8, 1.2), y0 * h * q.uniform(.92, 1.06), math.sin(a0 + j * 6.283 / m) * R * h * q.uniform(.8, 1.2)) for j in range(m)] + [(0, y0 * h + .04 * h, 0)], [(0, 1 + (j + 1) % m, 1 + j) for j in range(m)] + [(1 + j, 1 + (j + 1) % m, m + 1) for j in range(m)], 'feuille', np.array([c * 1.1] + [c * q.uniform(.7, 1.1) for _ in range(m)] + [ca * .3]), lisse=False, souple=6)
    return F
@meuble(None, False, portee=30.)
def herbes(t=.9, n=26, h=.55, col='#6f7048', graine=0):
    """Touffe d'herbes hautes et sèches ; un triangle par brin, visible des deux côtés."""
    F = Forme(); q = _g(graine); V, C, S, T = [], [], [], []
    for i in range(n): a, r = q.uniform(0, 6.28), t * math.sqrt(q.random()); x, z = math.cos(a) * r, math.sin(a) * r; b = q.uniform(0, 3.14); L = h * q.uniform(.5, 1.25); w = .012 + .012 * q.random(); c = np.array(coul(col), float) * q.uniform(.7, 1.2); k = len(V); V += [(x - math.cos(b) * w, -.04, z - math.sin(b) * w), (x + math.cos(b) * w, -.04, z + math.sin(b) * w), (x + q.uniform(-.24, .24), L, z + q.uniform(-.24, .24))]; C += [c * .5, c * .5, c * 1.15]; S += [0, 0, 50]; T += [(k, k + 2, k + 1), (k, k + 1, k + 2)]
    F.brut(V, np.tile((0, 1, 0), (len(V), 1)), np.array(V)[:, :2], T, 'feuille', np.clip(np.array(C), 0, 255), .0, S); return F
@meuble('propre', portee=70.)
def ronce(l=2.2, h=1.1, col='#3a4032', graine=0): F = Forme(); q = _g(graine); [houppe(F, (-l / 2 + l * (i + .5) / 3, h * q.uniform(.3, .45), q.uniform(-.25, .25)), (l * .24, h * q.uniform(.42, .56), l * .22), nuance(col, q.uniform(.75, 1.2)), 6, graine * 3 + i, 14) for i in range(3)]; F.solide((0, h * .4, 0), (l * .8, h * .8, l * .26)); return F
@meuble('propre', portee=85.)
def bloc_roche(t=1.4, graine=0, neige=0): F = Forme(); F.boule((0, t * .28, 0), (t * .66, t * .52, t * .56), 9, 'roche', '#5a5658', bruit=.34, graine=graine); neige and F.boule((0, t * .55, 0), (t * .5, t * .24, t * .42), 8, 'neige', '#b9c1d6', bruit=.2, graine=graine); F.solide((0, t * .3, 0), (t * .95, t * .8, t * .8)); return F
@meuble('propre', portee=70.)
def bois_mort(l=3.6, ray=.2, graine=0): F = Forme(); q = _g(graine); F.tube([(-l / 2 + l * t, ray * .8 + .1 * math.sin(t * 5), .14 * math.sin(t * 4 + graine)) for t in np.linspace(0, 1, 5)], np.linspace(ray, ray * .45, 5), 6, 'ecorce', '#4a3f3e'); [F.tube([(x * l, ray, 0), (x * l + .3, ray + q.uniform(.2, .8), s * q.uniform(.4, .9))], [ray * .35, .01], 4, 'ecorce', '#4a3f3e', bouts=False) for x, s in ((-.2, 1), (.08, -1), (.26, 1))]; F.solide((0, ray, 0), (l, ray * 2., ray * 1.8)); return F
@meuble('propre', portee=75.)
def cloture_vieille(l=3., graine=0):
    """Clôture de pâture : piquets penchés, fils et une planche pendante."""
    F = Forme(); q = _g(graine); F.boite((-l / 2, .55, 0), (.11, 1.3, .11), 'bois', '#5a4a42', 0, (q.uniform(-7, 7), 0, q.uniform(-7, 7)), bois=1); F.boite((0, .55, 0), (.09, 1.2, .09), 'bois', '#5f5048', 0, (q.uniform(-7, 7), 0, q.uniform(-7, 7)), bois=1); [F.tube([(-l / 2, y, 0), (0, y - q.uniform(0, .09), 0), (l / 2, y, 0)], .009, 3, 'metal', '#5a5254', bouts=False) for y in (.4, .72, 1.02)]; graine % 2 and F.boite((-l * .22, .66, .07), (l * .56, .13, .03), 'bois', '#6a5a4e', 0, (0, 0, q.uniform(-9, 9)), bois=0); F.solide((0, .6, 0), (l, 1.3, .12)); return F
# ── pont, tunnel ──
@meuble('propre', portee=110.)
def treillis(l=5., h=2.6, col='#5a4440'):
    """Travée de garde-corps en poutrelles rivetées, le long de X."""
    F = Forme(); [F.boite((0, y, 0), (l, .22, .2), 'metal', col, 0) for y in (.1, h)]; F.boite((0, 1.05, 0), (l, .1, .08), 'metal', nuance(col, .9), 0); [F.boite((s * l / 2, h / 2, 0), (.2, h, .22), 'metal', nuance(col, 1.1), 0) for s in (-1, 1)]; a = math.degrees(math.atan2(h - .2, l)); L = math.hypot(l, h - .2); [F.boite((0, h / 2, s * .05), (L - .1, .14, .05), 'metal', nuance(col, .85), 0, (0, 0, s * a)) for s in (-1, 1)]; [F.boite((x, h / 2 + dy, .1), (.5, .5, .03), 'metal', nuance(col, .8), 0) for x, dy in ((-l / 2 + .12, -h / 2 + .2), (-l / 2 + .12, h / 2 - .1), (0, 0))]; F.solide((0, h / 2, 0), (l, h + .2, .26)); return F
@meuble(None, portee=45.)
def rail_neons(l=1.5, lum=0): F = Forme(); F.boite((0, 0, 0), (.2, .08, l), 'metal_peint', '#6f6c72', .01); [F.cyl((x, -.06, -l * .44), (x, -.06, l * .44), .02, n=5, mat='uni', col='#c9e0c8' if lum else '#6a6d6a', lueur=1. if lum else 0) for x in (-.05, .05)]; return F
# ── lac, camp, objets ──
@meuble('propre', portee=70.)
def barque(col='#5a5048'):
    F = Forme(); X = np.linspace(-1.7, 1.7, 7); w = [.08, .45, .62, .66, .6, .42, .3]; V = []
    for x, a in zip(X, w): V += [(-a, .52 + .1 * abs(x) / 1.7, x), (-a * .6, .06, x * .95), (a * .6, .06, x * .95), (a, .52 + .1 * abs(x) / 1.7, x)]
    T = [t for i in range(6) for j in range(3) for a in (i * 4 + j,) for t in ((a, a + 1, a + 5), (a, a + 5, a + 4))]; F.mail(V, T, 'bois', col, lisse=False); F.mail(V, [t[::-1] for t in T], 'bois', nuance(col, .7), lisse=False); [F.boite((0, .36, z), (1.1, .04, .22), 'bois', nuance(col, 1.1), 0, bois=0) for z in (-.7, .6)]; F.boite((.1, .2, 0), (.09, .04, 2.4), 'bois', '#6a5a4c', 0, 9, bois=2); F.solide((0, .3, 0), (1.2, .6, 3.3)); return F
@meuble(None, portee=60.)
def tas_feuilles(t=1.2, graine=0, col='#5a4632'): F = Forme(); F.boule((0, -.05, 0), (t, .22, t * .8), 9, 'feuille', col, bruit=.25, graine=graine); return F
@meuble('propre', portee=45.)
def caisse_mil(l=.9): F = Forme(); F.boite((0, .2, 0), (l, .38, .46), 'bois', '#4a4e38', .015, bois=0); [F.boite((x, .2, 0), (.07, .4, .48), 'bois', '#3c4030', .006) for x in (-l * .32, l * .32)]; F.solide((0, .2, 0), (l, .4, .48)); return F
@meuble('propre', portee=75.)
def rondins(l=5., n=4, graine=0): F = Forme(); q = _g(graine); [F.cyl((-l / 2 + q.uniform(-.2, .2), .24 + j * .42, (i - (n - 1 - j) / 2) * .48), (l / 2 + q.uniform(-.2, .2), .24 + j * .42, (i - (n - 1 - j) / 2) * .48), .235, n=8, mat='ecorce', col=nuance('#5a4a42', q.uniform(.8, 1.2))) for j in range(n) for i in range(n - j)]; F.solide((0, n * .2, 0), (l, n * .42, n * .42)); return F
@meuble('propre', portee=60.)
def scie_ruban(): F = Forme(); F.boite((0, .75, 0), (5.4, .16, .9), 'metal', '#5a565c', .02); [F.boite((x, .35, z), (.12, .7, .12), 'metal', '#4a464c', 0) for x in (-2.4, 0, 2.4) for z in (-.36, .36)]; F.boite((-.2, 1.15, -.75), (1.3, 2.3, .5), 'metal_peint', '#4a5a50', .04); F.tour((-.2, .82, .0), [(0, 0), (.0, .01)], 6); F.cyl((-.2, .92, -.02), (-.2, .92, .02), .52, n=18, mat='metal', col='#8a868c'); [F.boite((-.2 + math.cos(a) * .53, .92 + math.sin(a) * .53, 0), (.09, .06, .03), 'metal', '#a5a2a6', 0, (0, 0, math.degrees(a) + 40)) for a in np.arange(12) * .5236]; F.cyl((-2.4, 1.06, 0), (2., 1.06, .0), .22, n=8, mat='ecorce', col='#5a4a42'); F.solide((0, .5, 0), (5.4, 1., .9)); F.solide((-.2, 1.2, -.75), (1.3, 2.4, .5)); return F
@meuble('propre', portee=30.)
def cloche(r=.62): F = Forme(); F.tour((0, 0, 0), [(r, 0), (r * .93, .08), (r * .72, r * .7), (r * .58, r * 1.2), (r * .3, r * 1.45), (0, r * 1.5)], 14, 'metal', '#5f5236'); F.cyl((0, -.12, 0), (0, r, 0), .035, n=6, mat='metal', col='#3a3638'); F.boule((0, -.12, 0), .09, 7, 'metal', '#3a3638'); F.boite((0, r * 1.5 + .08, 0), (1.9, .2, .24), 'bois', '#4a3d38', .02, bois=0); return F
@meuble(None, portee=60.)
def corde(l=3., noeud=1): F = Forme(); F.tube([(0, 0, 0), (.02, -l * .5, .01), (0, -l, 0)], .018, 5, 'tissu', '#8a7a5e', bouts=False, souple=[0, 20, 44]); noeud and F.tube([(math.sin(a) * .13, -l - .17 + math.cos(a) * .17, 0) for a in np.linspace(0, 6.283, 11)], .018, 5, 'tissu', '#8a7a5e', bouts=False, souple=46); return F
@meuble(None, False, portee=26.)
def debris(t=1.4, n=12, graine=0, cols='#8a8478,#5a5450,#6a4a3e,#4a5058'):
    """Petits déchets au sol : papiers, tôles, bouts de bois."""
    F = Forme(); q = _g(graine); C = cols.split(','); [F.boite((q.uniform(-t, t), .015 + .02 * q.random(), q.uniform(-t, t)), (q.uniform(.08, .4), .02, q.uniform(.05, .2)), ('papier', 'bois', 'metal')[i % 3], C[q.integers(len(C))], 0, (q.uniform(-8, 8), q.uniform(0, 360), q.uniform(-8, 8))) for i in range(n)]; return F
# ── portées réduites des meubles d'intérieur ──
INT = 'chaise table table_ronde table_basse canape fauteuil lit table_nuit lampe_table armoire commode etagere pile_livres tele_vieille meuble_tele cheminee plante carton caisse comptoir frigo cuisiniere micro_ondes lavabo miroir toilette bougie suspension horloge cadre affiche decalque rideau radiateur extincteur distributeur matelas tabouret poubelle fusil bois_cerf trophees etabli portemanteau brancard cierge flaque crane telephone peluche armoire_outils chariot_outils seau papiers conserve hachette hache valise banc_eglise'.split()
regle(24., *INT); regle(16., 'pile_livres', 'cadre', 'affiche', 'bougie', 'horloge', 'conserve', 'papiers', 'decalque', 'crane', 'peluche', 'hachette', 'miroir', 'telephone'); regle(75., 'tombe', 'cabine', 'banc_public', 'benne', 'distributeur'); regle(80., 'maison_vide', 'voiture', 'pantin')
if __name__ == '__main__':
    n = lambda f: len(f.fini()['f']); print('  '.join(f'{k}:{n(v[0]())}' for k, v in F_.items()))
