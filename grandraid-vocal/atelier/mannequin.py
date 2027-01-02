"""Le squelette : un morceau = une image posée sur un filet de triangles ; on déplace les nœuds du filet.
La tête a un relief (elle tourne pour de vrai), les piques plient, les bras ont épaule, coude et poignet."""
import numpy as np, math

def lisse(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def rot(P, c, a):
    """Tourne les points P autour de c de a radians (a : nombre ou un par point). Positif = sens des aiguilles d'une montre à l'écran."""
    c = np.asarray(c, float); d = P - c; ca, sa = np.cos(a), np.sin(a); return c + np.stack([d[..., 0] * ca - d[..., 1] * sa, d[..., 0] * sa + d[..., 1] * ca], -1)

class Couche:
    def __init__(s, nom, img, pas=26):
        s.nom, s.img = nom, img; al = img[..., 3] > 2; ys, xs = np.nonzero(al); x0, x1, y0, y1 = xs.min() - 3, xs.max() + 4, ys.min() - 3, ys.max() + 4
        nx, ny = max(1, math.ceil((x1 - x0) / pas)), max(1, math.ceil((y1 - y0) / pas)); gx, gy = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); idx = -np.ones((ny + 1, nx + 1), int); V, T = [], []
        def som(j, i):
            if idx[j, i] < 0: idx[j, i] = len(V); V.append((gx[i], gy[j]))
            return idx[j, i]
        for j in range(ny):
            for i in range(nx):
                if al[max(int(gy[j]) - 2, 0):int(gy[j + 1]) + 3, max(int(gx[i]) - 2, 0):int(gx[i + 1]) + 3].any():
                    a, b, c, d = som(j, i), som(j, i + 1), som(j + 1, i), som(j + 1, i + 1); T += [(a, b, c), (b, d, c)] if (i + j) % 2 else [(a, b, d), (a, d, c)]
        s.V = np.array(V, float); s.T = np.array(T); s.boite = (max(x0, 0), max(y0, 0), min(x1, img.shape[1]), min(y1, img.shape[0]))

def membre(P, os_, angles, souple=34, rigide=False):
    """os_ = articulations [épaule, coude, poignet, bout] ; angles en degrés ajoutés à chacune. Le pli est arrondi, pas cassé."""
    Q = P.copy(); O = np.asarray(os_, float); poids = []
    for j in range(len(O) - 1):
        d = O[j + 1] - O[j]; d /= np.hypot(*d); 
        if j: e = O[j] - O[j - 1]; e /= np.hypot(*e); d = d + e; d /= np.hypot(*d)
        poids.append(lisse(.5 + ((P - O[j]) @ d) / (2 * souple)) if j and not rigide else np.ones(len(P)))
    for j in range(len(O) - 2, -1, -1):
        if j < len(angles) and angles[j]: Q = rot(Q, O[j], math.radians(angles[j]) * poids[j])
    return Q

def meches(P, L, A, courbe=1.4):
    """Piques, oreilles, queues : L = [(base, bout, demi-largeur)], A = angles (degrés) au bout. Chaque point suit la mèche la plus proche."""
    S, W = [], []
    for b, t, l in L:
        b, t = np.asarray(b, float), np.asarray(t, float); u = t - b; n = np.hypot(*u); u /= n; d = P - b; s = np.clip((d @ u) / n, 0, 1.25); e = np.hypot(*(d - np.outer(np.clip(d @ u, 0, n * 1.25), u)).T); S.append(s); W.append(np.exp(-(e / l) ** 2 * 1.6) * (s > 0))
    S, W = np.array(S), np.array(W); W /= np.maximum(W.sum(0), 1); D = np.zeros_like(P)
    for (b, *_), a, s, w in zip(L, A, S, W): D += (rot(P, b, math.radians(a) * s ** courbe) - P) * w[:, None]
    return P + D

def relief(P, crane, bosses=()):
    """Profondeur de chaque point : boule du crâne + bosses (museau, nez…) ; négatif derrière (piques)."""
    cx, cy, rx, ry, rz = crane; r2 = ((P[:, 0] - cx) / rx) ** 2 + ((P[:, 1] - cy) / ry) ** 2; r = np.sqrt(r2); Z = np.where(r < 1, rz * (1 - r2), -2 * rz * np.minimum(r - 1, .55) * .8)
    for x, y, l, z in bosses: Z = Z + z * np.exp(-((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2) / (l * l))
    return Z

def zones(P, L, v):
    """Petites poussées locales (sourcils, pupilles, joues) : L = [(x, y, rx, ry, dx, dy)] × v."""
    D = np.zeros_like(P)
    for x, y, rx, ry, dx, dy in L: r = ((P[:, 0] - x) / rx) ** 2 + ((P[:, 1] - y) / ry) ** 2; w = np.where(r < 1, (1 - r) ** 2, 0); D[:, 0] += w * dx * v; D[:, 1] += w * dy * v
    return P + D

class Mannequin:
    """Réglages communs ; chaque perso donne ses points (persos/<cle>.py)."""
    def __init__(s, cle, D, images):
        s.cle, s.D = cle, D; s.c = {n: Couche(n, i, D.get('pas', {}).get(n, 30 if n == 'corps' else 60 if n.startswith('main') else 24)) for n, i in images.items()}; s.ordre = list(images); s.Z = {n: relief(s.c[n].V, D['crane'], D.get('bosses', ())) for n in s.ordre if n.startswith('tete')}
    def corps(s, P, p):
        D = s.D; hy, py = D['hanche'][1], D['pieds']; h = lisse((py - P[:, 1]) / (py - hy)); ep = D['epaules']; Q = P.copy()
        # respiration : la cage s'ouvre et les épaules montent
        g = np.exp(-((P[:, 1] - ep[1]) / (abs(hy - ep[1]) * .75)) ** 2); Q[:, 0] += (P[:, 0] - ep[0]) * g * .035 * p['resp']; Q[:, 1] -= lisse((hy - P[:, 1]) / (hy - ep[1])) * D.get('souffle', 5) * p['resp']
        if D.get('queues'): Q = meches(Q, D['queues'], [p.get(f'q{i}', 0) for i in range(len(D['queues']))], 1.15)
        # bassin et buste
        Q = rot(Q, D['hanche'], np.radians(p['penche']) * lisse((hy + 30 - P[:, 1]) / (hy + 30 - ep[1]))); Q[:, 0] += p['bx'] * h; Q[:, 1] += p['by'] * h
        e = p['ecrase']; Q[:, 1] = py + (Q[:, 1] - py) * (1 + e); Q[:, 0] = D['hanche'][0] + (Q[:, 0] - D['hanche'][0]) * (1 - e * .7)
        return Q
    def accroche(s, Q, a, p, suit=.6):
        a = np.asarray(a, float); R = s.corps(np.array([a, a + (0, -40), a + (0, 40)]), p); d = R[1] - R[2]; f = math.atan2(d[0], -d[1]); return rot(Q, a, f * suit) + (R[0] - a)
    def tete(s, P, Z, p):
        D = s.D; cou = np.asarray(D['cou'], float); cx, cy = D['crane'][:2]; Q = P
        if D.get('sourcils') and p['sourcil']: Q = zones(Q, D['sourcils'], p['sourcil'])
        if D.get('pupilles'): Q = zones(Q, [(x, y, rx, ry, p['regx'], p['regy']) for x, y, rx, ry in D['pupilles']], 1.)
        L = D['piques'] + D.get('oreilles', []); Q = meches(Q, L, [p.get(f'p{i}', 0) for i in range(len(D['piques']))] + [p.get(f'o{i}', 0) for i in range(len(D.get('oreilles', [])))])
        y, t = math.radians(p['lacet']), math.radians(p['tang']); X = Q - (cx, cy); x = X[:, 0] * math.cos(y) + Z * math.sin(y); z = Z * math.cos(y) - X[:, 0] * math.sin(y) * .35; h = X[:, 1] * math.cos(t) + z * math.sin(t); z = z * math.cos(t)
        k = 1 + z / (D['crane'][4] * 16); Q = np.stack([x * k, h * k], 1) * (1 + p.get('zoom', 0)) + (cx, cy)
        return rot(Q, cou, math.radians(p['roul'])) + (p['tx'], p['ty'])
    def pose(s, p):
        R = {}
        for n in s.ordre:
            P = s.c[n].V
            if n.startswith('tete'): Q = s.accroche(s.tete(P, s.Z[n], p), s.D['cou'], p, .8)
            elif n[:4] in ('bras', 'main') and 'bras' + n[4:] in s.D['membres']:
                b = 'bras' + n[4:]; M = s.D['membres'][b]; N = M.get('neutre', (0, 0, 0)); A = [N[j] + p.get(f'{b}{j}', 0) for j in range(3)]; Q = membre(P, M['os'], A, M.get('souple', 34), n[0] == 'm') + (p.get(f'{b}x', 0), p.get(f'{b}y', 0)); Q = s.accroche(Q, M['os'][0], p, 1.)
            else: Q = s.corps(P, p)
            R[n] = Q
        return R
