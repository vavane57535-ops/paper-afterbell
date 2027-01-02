"""Les mouvements. Un geste = des poses clés ; un ressort passe de l'une à l'autre (élan, dépassement, retour) et les
piques, oreilles et queues traînent derrière la tête. Chaque geste part de la pose calme et y revient : l'appli les
enchaîne au hasard sans à-coup."""
import math, numpy as np
IPS = 24
BASE = dict(lacet=0, tang=0, roul=0, tx=0, ty=0, bx=0, by=0, penche=0, ecrase=0, resp=0, regx=0, regy=0, sourcil=0, zoom=0)
VIF = dict(lacet=11, tang=13, roul=12, tx=13, ty=14, bx=10, by=14, penche=10, ecrase=20, regx=30, regy=30, sourcil=22, zoom=16)
AMOR = dict(regx=1, regy=1, sourcil=.9, lacet=.8, bx=.85, penche=.75, zoom=.8)

def suit(cles, duree, boucle=False, fin=True, noms=(), vif=1.):
    """Ressort amorti image par image entre les poses clés [(temps, {…})] ; rend une liste de dictionnaires."""
    cles = sorted(cles, key=lambda c: c[0]); noms = {k for k in set(noms) | set(BASE) | {k for _, c in cles for k in c} if k[0] not in '_='}; n = round(duree * IPS); H = 8; dt = 1 / IPS / H
    K = cles if boucle else [(-1, {})] + cles + ([(duree - .42, {})] if fin else []); q = {k: float(K[0][1].get(k, 0)) for k in noms}; v = dict.fromkeys(noms, 0.); R = []
    for tour in range(3 if boucle else 1):
        R = []
        for i in range(n):
            t = i / IPS - .07; c = [b for a, b in K if a <= t + 1e-9]; c = c[-1] if c else ({} if not boucle else K[-1][1]); R.append(dict(q, **{k: x for k, x in c.items() if k[0] == '='}))   # =mainD : pose de la main, changée pendant le mouvement
            for h in range(H):
                t = (i + h / H) / IPS; c = [b for a, b in K if a <= t + 1e-9]; c = c[-1] if c else K[-1][1]
                for k in noms:
                    w = VIF.get(k, 11 if k[-1] == '0' else 14 if k[-1] == '1' else 17) * vif * c.get('_vif', 1); z = AMOR.get(k, .66); v[k] += ((c.get(k, 0.) - q[k]) * w * w - 2 * z * w * v[k]) * dt; q[k] += v[k] * dt
    if not boucle and fin:                                                     # atterrit pile sur la pose calme
        m = 7
        for j in range(m): f = 1 - (j + 1) / m; f = f * f * (3 - 2 * f); R[n - m + j] = {k: x * f for k, x in R[n - m + j].items() if k[0] != '='}
    return R

def traine(M, R, boucle, vent=1.):
    """Les mèches : chaque pique est un ressort poussé par l'accélération de sa racine."""
    D = M.D; L = D['piques'] + D.get('oreilles', []); Q = D.get('queues', []); n = len(R); tours = 3 if boucle else 1; A = np.zeros((n, len(L) + len(Q)))
    from mannequin import relief
    def base(p):
        B = np.array([b for b, *_ in L] + [D['crane'][:2]], float); T = M.accroche(M.tete(B, relief(B, D['crane'], D.get('bosses', ())), dict(p, **{f'p{i}': 0 for i in range(9)})), D['cou'], p, .8)[:-1]
        return np.vstack([T, M.corps(np.array([b for b, *_ in Q], float), p)]) if Q else T
    X = np.array([base(p) for p in R]); axes = np.array([np.subtract(t, b) for b, t, *_ in L + Q], float); lon = np.hypot(*axes.T); N = np.stack([-axes[:, 1], axes[:, 0]], 1) / lon[:, None]
    k0 = np.array([60.] * len(D['piques']) + [150.] * (len(L) - len(D['piques'])) + [26.] * len(Q)) * (1 + .18 * np.sin(np.arange(len(L) + len(Q)) * 2.1)); c0 = np.sqrt(k0) * .62; g = np.array([52.] * len(D['piques']) + [30.] * (len(L) - len(D['piques'])) + [60.] * len(Q)) * D.get('mou', 1.); borne = np.array([13.] * len(D['piques']) + [12.] * (len(L) - len(D['piques'])) + [16.] * len(Q))
    a = np.zeros(len(k0)); va = np.zeros(len(k0)); ac = np.zeros_like(X)
    for i in range(n): ac[i] = (X[(i + 1) % n if boucle else min(i + 1, n - 1)] - 2 * X[i] + X[(i - 1) % n if boucle else max(i - 1, 0)]) * IPS * IPS
    for tour in range(tours):
        for i in range(n):
            f = -(ac[i] * N).sum(1) / lon * g
            for _ in range(6): va += (f - k0 * a - c0 * va) / (6 * IPS) ; a = a + va / (6 * IPS)
            A[i] = borne * np.tanh(a / borne)
    if not boucle: A *= np.minimum(1, np.arange(n)[::-1] / 7.)[:, None]
    for i, p in enumerate(R):
        ph = 2 * math.pi * i / n
        for j in range(len(L) + len(Q)):
            o = vent * (.9 if j < len(D['piques']) else 0 if j < len(L) else 3.2) * math.sin(ph * (1 if n > 30 else 0) + j * .9) - (vent * (.9 if j < len(D['piques']) else 0 if j < len(L) else 3.2) * math.sin(j * .9))
            nom = f'p{j}' if j < len(D['piques']) else f'o{j - len(D["piques"])}' if j < len(L) else f'q{j - len(L)}'; p[nom] = p.get(nom, 0) + A[i, j] + o
    return R

def calme(D, T=3.2):
    """Respiration et petits balancements : tout repasse par la pose calme deux fois par boucle (portes de sortie vers un geste)."""
    n = round(T * IPS); R = []; c = D.get('calme', {})
    for i in range(n):
        a = 2 * math.pi * i / n; p = dict(BASE, resp=math.sin(a), roul=1.1 * math.sin(a), lacet=2.2 * math.sin(2 * a), tang=1.2 * math.sin(a), ty=-1.5 * math.sin(a), bx=2.2 * math.sin(a), penche=.5 * math.sin(a))
        for k, v in c.items(): p[k] = p.get(k, 0) + v * math.sin(a)
        R.append(p)
    return R

def scenes(M):
    D = M.D; S = {}; G = D['gestes']; s = D['sens']; cri, sou = D['cri'], D['souffler']; noms = [k for g in G.values() for _, c in g[1] for k in c] + list(cri) + list(sou); noms = [k for k in noms if k[0] not in '_=']
    S['repos'] = (traine(M, calme(D), True), True)
    for g, (d, c) in G.items():
        R = suit(c, d, noms=noms); n = len(R)
        for i, p in enumerate(R): p['resp'] += .8 * math.sin(2 * math.pi * i / n)
        S[g] = (traine(M, R, False), False)
    sec = lambda t, **k: (t, {**{a: b for a, b in cri.items()}, **{a: cri.get(a, 0) + b for a, b in k.items()}, '_vif': 2.2})
    n = 12; R = suit([(0, cri)], n / IPS, True, noms=noms)                       # cri : tout tremble
    for i, p in enumerate(R): a = 2 * math.pi * i / n; p['tx'] += 5 * math.sin(3 * a); p['ty'] += 4 * math.sin(4 * a + 1); p['roul'] += 1.6 * math.sin(2 * a); p['ecrase'] += .012 * math.sin(3 * a); [p.__setitem__(k, p[k] + 5 * math.sin(3 * a + j * 1.7)) for j, k in enumerate(k for k in p if k.startswith('bras') and k[-1] in '12')]
    S['crie'] = (traine(M, R, True, 0), True)
    R = suit([(0, dict(D.get('elan', dict(ecrase=-.07, tang=7, ty=10, zoom=-.03, sourcil=-.6)), _vif=2.4)), (.125, dict(cri, ecrase=cri.get('ecrase', 0) + .05, _vif=1.9))], .375, fin=False, noms=noms); S['crie_debut'] = (traine(M, R, False, 0), False)
    def fin(P): n = 10; return [{k: v * (1 - a) ** 2 * math.cos(a * 4.2) if k[0] != '=' else v for k, v in P.items() if k[0] != '_' and (k[0] != '=' or a < .3)} for a in np.arange(n) / (n - 1)]
    S['crie_fin'] = (traine(M, fin({k: v for k, v in S['crie'][0][-1].items()}), False, 0), False)
    n = 24; R = suit([(0, sou)], n / IPS, True, noms=noms)
    for i, p in enumerate(R): a = 2 * math.pi * i / n; p['tx'] += s * 3 * math.sin(a); p['tang'] += .9 * math.sin(a); p['roul'] += .5 * math.sin(6 * a); p['zoom'] += .004 * math.sin(6 * a)
    S['souffle'] = (traine(M, R, True, 0), True)
    R = suit([(0, dict(tang=-5, tx=-10 * s, ty=-6, penche=-4 * s, ecrase=.035, resp=1.6, sourcil=.7)), (.25, sou)], .42, fin=False, noms=noms); S['souffle_debut'] = (traine(M, R, False, 0), False)
    S['souffle_fin'] = (traine(M, fin(S['souffle'][0][-1]), False, 0), False)
    return S
