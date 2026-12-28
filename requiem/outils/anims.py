"""Bibliothèque d'animations : captures CMU nettoyées et gestes posés à la main -> res/anims.bin"""
import sys, os, json, math, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bvh import *; from corps import rig, ANG
S = rig(H=1.52, tete=.355, epaule=.13, hanche=.07, jambe=.45, bras=.215, avant=.2, main=.08, pied=.155)
OS = ['bassin', 'colonne', 'torse', 'cou', 'tete'] + [f'{b}_{g}' for g in 'GD' for b in ('epaule', 'bras', 'avant', 'main', 'doigts', 'pouce', 'cuisse', 'jambe', 'pied', 'orteil')]; I = {n: i for i, n in enumerate(OS)}
PP = S.pere
PERE = [-1 if S.n[PP[S.n.index(n)]] == 'racine' else I[S.n[PP[S.n.index(n)]]] for n in OS]; POS = np.array([S.P[n] for n in OS]); REL = np.array([POS[i] - (POS[p] if p >= 0 else 0) for i, p in enumerate(PERE)]); HY = S.hy; FPS = 30; A = math.degrees(ANG)
SRC = dict(bassin='Hips', colonne='Spine', torse='Spine1', cou='Neck1', tete='Head')
for g, L in (('G', 'Left'), ('D', 'Right')): SRC.update({f'epaule_{g}': L + 'Shoulder', f'bras_{g}': L + 'Arm', f'avant_{g}': L + 'ForeArm', f'main_{g}': L + 'Hand', f'cuisse_{g}': L + 'UpLeg', f'jambe_{g}': L + 'Leg', f'pied_{g}': L + 'Foot', f'orteil_{g}': L + 'ToeBase'})
ID = np.array([0, 0, 0, 1.])
def monde(q, r):
    """FK sur le squelette type : q locaux [t,j,4], r racine [t,3] (décalage du bassin, en hauteurs de hanche)."""
    W = np.zeros_like(q); P = np.zeros(q.shape[:2] + (3,))
    for j, p in enumerate(PERE):
        if p < 0: W[:, j] = q[:, j]; P[:, j] = POS[j] + r * HY
        else: W[:, j] = qm(W[:, p], q[:, j]); P[:, j] = P[:, p] + qv(W[:, p], REL[j])
    return P, W
def local(W): return np.stack([W[:, j] if p < 0 else qm(qi(W[:, p]), W[:, j]) for j, p in enumerate(PERE)], 1)
def lisse(x, s):
    from scipy.ndimage import gaussian_filter1d; return gaussian_filter1d(x, s, axis=0, mode='nearest')
def continu(q):
    q = q.copy()
    for t in range(1, len(q)): d = np.sum(q[t] * q[t - 1], -1) < 0; q[t][d] *= -1
    return q
def capture(nom, t0=0, t1=1e9, doux=.8, ecart=7, buste=1.):
    """-> q locaux, racine (hauteurs de hanche, repère du sujet), avant de tout nettoyage."""
    n, p, P, R = lit(nom, FPS); k = {b: n.index(a) for b, a in SRC.items()}; h = P[0, k['cuisse_G'], 1] - min(P[0, n.index('LeftToeBase'), 1], P[0, n.index('RightToeBase'), 1]) * 1.0; h = P[0, k['bassin'], 1] - P[0, n.index('LeftFoot'), 1] + (P[0, n.index('LeftFoot'), 1] - P[0, n.index('LeftToeBase'), 1]) * 1.2; f = slice(1 + int(t0 * FPS), 1 + int(min(t1 * FPS, 1e8))); W = np.zeros((len(P[f]), len(OS), 4)); W[:] = ID
    for b, j in k.items():
        D = qm(R[f, j], qi(R[0, j])[None]); g = b[-2:]
        if b.split('_')[0] in ('bras', 'avant', 'main'): c = 1 if g == '_G' else -1; D = qm(D, euler(0, 0, c * A)[None])
        if b.split('_')[0] == 'epaule': D = qm(D, euler(0, 0, 0)[None])
        W[:, I[b]] = D
    q = local(np.where(np.linalg.norm(W, axis=-1, keepdims=True) > 0, W, ID)); 
    for g in 'GD':
        c = 1 if g == 'G' else -1; q[:, I['epaule_' + g]] = slerp(np.broadcast_to(ID, q[:, 0].shape), q[:, I['epaule_' + g]], .6); q[:, I['bras_' + g]] = qm(euler(0, 0, c * ecart)[None], q[:, I['bras_' + g]]); q[:, I['doigts_' + g]] = doigts(22, c); q[:, I['pouce_' + g]] = euler(0, c * 12, c * -10); q[:, I['main_' + g]] = slerp(np.broadcast_to(ID, q[:, 0].shape), q[:, I['main_' + g]], .6); q[:, I['orteil_' + g]] = slerp(np.broadcast_to(ID, q[:, 0].shape), q[:, I['orteil_' + g]], .7)
    r = P[f, k['bassin']] / h; q = continu(q); q = qn(lisse(q, doux)) if doux else q; return q, lisse(r, doux) if doux else r
def doigts(a, c, ax=None): d = np.array([c * S.d[0], S.d[1], 0]); n = np.array([-math.sin(ANG) * c, -math.cos(ANG), 0]); ax = np.cross(d, n); s = math.sin(math.radians(a) / 2); return np.array([*(ax * s), math.cos(math.radians(a) / 2)])
def cap(q):
    """Direction du bassin au sol."""
    f = qv(q[:, 0], np.array([0, 0, 1.])); return np.arctan2(f[:, 0], f[:, 2])
def tourne(q, r, a):
    a = np.broadcast_to(np.asarray(a, float), (len(q),)); Y = q_axe(1, a); q = q.copy(); q[:, 0] = qm(Y, q[:, 0]); return q, qv(Y, r)
def pose_sol(q, r):
    """Recale la hauteur pour que le pied le plus bas touche le sol."""
    P, W = monde(q, r); b = np.min(np.stack([P[:, I['pied_G'], 1] - S.P['pied_G'][1], P[:, I['pied_D'], 1] - S.P['pied_D'][1], P[:, I['orteil_G'], 1] - S.P['orteil_G'][1], P[:, I['orteil_D'], 1] - S.P['orteil_D'][1]], 1), 1); return b / HY
def cycle(nom, t0=0, t1=1e9, vise=None, doux=.8, ecart=7, sens=1, penche=0, force=None, avance=None, bond=False):
    """Extrait le meilleur cycle de marche ou de course, le boucle et le met sur place."""
    q, r = capture(nom, t0, t1, doux, ecart); a = np.unwrap(cap(q)); d = r[-1] - r[0]; v = np.gradient(r, axis=0)[:, [0, 2]]; a = lisse(a, 12); q, _ = tourne(q, r, -a); ry = r[:, 1]; v2 = lisse(v, 4); c, s = np.cos(-a), np.sin(-a); vx, vz = v2[:, 0] * c + v2[:, 1] * s, -v2[:, 0] * s + v2[:, 1] * c
    P, W = monde(q, np.stack([0 * ry, ry - 1, 0 * ry], 1)); ax = np.array([0, 0, 1.]) if avance is None else np.array(avance); z = (P[:, I['pied_G']] - P[:, I['pied_D']]) @ ax; pk = [i for i in range(2, len(z) - 2) if z[i] == z[max(0, i - 5):i + 6].max() and z[i] > z.max() * .45]; best = None
    for i in range(len(pk)):
        for j in range(i + 1, min(i + 2, len(pk))):
            x, y = pk[i], pk[j]; e = np.sum((P[x] - P[y])[:, :] ** 2) + 4 * np.sum(((P[min(x + 1, len(P) - 1)] - P[x]) - (P[min(y + 1, len(P) - 1)] - P[y])) ** 2) + .002 * abs(y - x - (vise or 1) * FPS) ** 2 * (vise is not None)
            if y - x > 10 and (best is None or e < best[0]): best = (e, x, y)
    if best is None:  # prise trop courte : une demi-foulée suivie de son reflet
        nk = [i for i in range(2, len(z) - 2) if z[i] == z[max(0, i - 4):i + 5].min() and z[i] < z.min() * .45]; L = sorted([(i, 1) for i in pk] + [(i, -1) for i in nk]); pr = [(L[i][0], L[i + 1][0], L[i][1]) for i in range(len(L) - 1) if L[i][1] != L[i + 1][1]]
        if not pr: raise SystemExit(f'{nom} : pas de cycle ({pk} {nk})')
        o = [I[n[:-1] + ('D' if n[-1] == 'G' else 'G')] if n[-2:] in ('_G', '_D') else I[n] for n in OS]; mir = lambda k: k[..., o, :] * [1, -1, -1, 1]; er = [np.sum((1 - np.abs(np.sum(mir(q[j]) * q[i], -1)))) for i, j, _ in pr]; x, y, sg = pr[int(np.argmin(er))]; n = y - x; H = q[x:y].copy(); w = np.arange(n) / n; c0 = mir(q[y]); c0 = c0 * np.sign(np.sum(c0 * q[x], -1, keepdims=True)); m = slerp(c0, q[x], np.full(len(OS), .5)); d0, d1 = qm(m, qi(q[x])), qm(mir(m), qi(q[y] * np.sign(np.sum(q[y] * mir(m), -1, keepdims=True))))
        for j in range(len(OS)): H[:, j] = qm(slerp(np.broadcast_to(d0[j], (n, 4)), np.broadcast_to(d1[j], (n, 4)), w), H[:, j])
        Q = np.concatenate([H, mir(H)]) if sg > 0 else np.concatenate([mir(H), H]); hy = ry[x:y] + w * 0; hy = hy - w * (ry[y] - ry[x]); ry2 = np.concatenate([hy, hy]); vit = math.hypot(vx[x:y].mean(), vz[x:y].mean()) * FPS; R = np.stack([0 * ry2, ry2 - 1, 0 * ry2], 1); Q = continu(Q); b = pose_sol(Q, R); R[:, 1] -= b.min(); return dict(q=Q, r=R, boucle=1, vit=vit, dur=2 * n / FPS)
    x, y = best[1:]; n = y - x; Q = q[x:y].copy(); ry = ry[x:y].copy(); w = np.arange(n) / n; qe = q[y] * np.sign(np.sum(q[y] * q[x], -1, keepdims=True)); dq = qm(q[x], qi(qe))
    for j in range(len(OS)): Q[:, j] = qm(slerp(np.broadcast_to(ID, (n, 4)), np.broadcast_to(dq[j], (n, 4)), w), Q[:, j])
    ry += w * (ry[0] - r[y, 1]); vit = math.hypot(vx[x:y].mean(), vz[x:y].mean()) * FPS; lat = r[x:y, [0, 2]] - np.linspace(0, 1, n)[:, None] * (r[y] - r[x])[None, [0, 2]] - r[x, [0, 2]]; ca, sa = np.cos(-a[x:y]), np.sin(-a[x:y]); lx = lat[:, 0] * ca + lat[:, 1] * sa; lz = -lat[:, 0] * sa + lat[:, 1] * ca; lx -= lx.mean(); lz -= lz.mean()
    R = np.stack([lx, ry - 1, lz], 1); b = pose_sol(Q, R); R[:, 1] -= (np.median(b) if bond else lisse(np.concatenate([b, b, b])[:, None], 2)[n:2 * n, 0] * .85 + b.min() * .0 + np.median(b) * .15)
    if penche: Q[:, 1] = qm(euler(penche, 0, 0)[None], Q[:, 1])
    if sens < 0: Q, R = Q[::-1], R[::-1]
    return dict(q=Q, r=R, boucle=1, vit=vit, dur=n / FPS)
def geste(nom, t0, t1, doux=.8, ecart=5, boucle=0, sol=1, face=1, avance=1, vite=1., fondu=.4, tour=0):
    """Extrait un geste. Le déplacement au sol est gardé (racine) si avance=1."""
    q, r = capture(nom, t0, t1, doux, ecart); a = cap(q)[0] if face == 1 else np.unwrap(cap(q)) if face == 2 else 0; q, r = tourne(q, r - r[0] * [1, 0, 1], -a + math.radians(tour)); r = r - [0, 1, 0]
    if sol: b = pose_sol(q, r); r[:, 1] -= np.median(b) if sol == 2 else lisse(b[:, None], 1.5)[:, 0]
    if not avance: r[:, [0, 2]] = 0
    if vite != 1: n = max(3, int(len(q) / vite)); x = np.linspace(0, len(q) - 1, n); i = np.minimum(x.astype(int), len(q) - 2); f = x - i; q = slerp(q[i], q[i + 1], np.repeat(f[:, None], len(OS), 1)); r = r[i] + (r[i + 1] - r[i]) * f[:, None]
    if boucle: q, r = boucler(q, r, fondu)
    return dict(q=q, r=r, boucle=boucle, dur=len(q) / FPS)
def boucler(q, r, fondu=.4):
    n = int(fondu * FPS); N = len(q) - n; w = np.linspace(0, 1, n); w = w * w * (3 - 2 * w); Q = q[:N].copy(); R = r[:N].copy(); Q[:n] = slerp(q[N:], q[:n], np.repeat(w[:, None], len(OS), 1)); R[:n] = r[N:] + (r[:n] - r[N:]) * w[:, None]; return Q, R
def miroir(c):
    q, r = c['q'].copy(), c['r'].copy() * [-1, 1, 1]; o = [I[n[:-1] + ('D' if n[-1] == 'G' else 'G')] if n[-2:] in ('_G', '_D') else I[n] for n in OS]; q = q[:, o] * [1, -1, -1, 1]; return {**c, 'q': q, 'r': r}
# ───────────── gestes posés à la main ─────────────
""" Une pose : dict. Angles en degrés, positifs vers l'avant / vers l'extérieur.
 bras=(avant, écart, tour, vrille)  coude=flexion  main=(flexion, tour)  doigts=pli  (suffixes _G/_D ; sans suffixe : les deux)
 cuisse=(avant, écart, tour)  genou=flexion  pied=flexion  | pieds=((x,z,y,tour,pointe), (...)) en hauteurs de hanche -> cinématique inverse
 bassin=(penche, tour, incline)  pos=(x,y,z)  dos, buste, cou, tete = (penche, tour, incline) """
def pose_q(p):
    q = np.tile(ID, (len(OS), 1)); r = np.array(p.get('pos', (0, 0, 0)), float); E = lambda k: euler(*p.get(k, (0, 0, 0))); q[0] = E('bassin'); q[1] = E('dos'); q[2] = E('buste'); q[3] = E('cou'); q[4] = E('tete')
    for g, c in (('G', 1), ('D', -1)):
        G = lambda k, d: p.get(f'{k}_{g}', p.get(k, d)); av, ec, to, vr = (*G('bras', (0, 8, 0, 0)), 0, 0)[:4]; d = np.array([c * S.d[0], S.d[1], 0]); s = math.sin(math.radians(vr * c) / 2); tw = np.array([*(d * s), math.cos(math.radians(vr) / 2)]); q[I['bras_' + g]] = qm(qm(euler(0, -c * to, 0), euler(-av, 0, 0)), qm(euler(0, 0, c * (ec - (90 - A))), tw)); q[I['epaule_' + g]] = euler(0, 0, c * G('epaule', 0)); f = G('coude', 12); ax = np.array([-math.sin(ANG), -c * math.cos(ANG), 0]); s = math.sin(math.radians(f) / 2); q[I['avant_' + g]] = np.array([*(ax * s), math.cos(math.radians(f) / 2)])
        m = G('main', (0, 0)); q[I['main_' + g]] = qm(np.array([*(d * math.sin(math.radians(m[1] * c) / 2)), math.cos(math.radians(m[1]) / 2)]), doigts(m[0], c)); q[I['doigts_' + g]] = doigts(G('doigts', 22), c); q[I['pouce_' + g]] = euler(0, c * 12, c * -10) if G('doigts', 22) < 50 else euler(0, c * 40, c * -20)
        av, ec, to = (*G('cuisse', (0, 0, 0)), 0, 0)[:3]; q[I['cuisse_' + g]] = qm(qm(euler(0, c * to, 0), euler(-av, 0, 0)), euler(0, 0, c * ec)); q[I['jambe_' + g]] = euler(G('genou', 0), 0, 0); q[I['pied_' + g]] = euler(-G('pied', 0), 0, 0); q[I['orteil_' + g]] = euler(-G('orteil', 0), 0, 0)
    if 'pieds' in p:
        for (g, c), t in zip((('G', 1), ('D', -1)), p['pieds']):
            if t is None: continue
            x, z, y, to, po = (*t, 0, 0, 0)[:5]; a, b, e = (POS[I[k + g]] for k in ('cuisse_', 'jambe_', 'pied_')); hip = POS[0] + r * HY + qv(q[0], a - POS[0]); cib = np.array([x * HY, POS[I['pied_' + g], 1] + y * HY, z * HY]); l1, l2 = np.linalg.norm(b - a), np.linalg.norm(e - b); D = cib - hip; L = min(np.linalg.norm(D), (l1 + l2) * .9995); D /= np.linalg.norm(D); co = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); al = math.acos(np.clip(co, -1, 1)); yaw = euler(0, c * to, 0); fw = qv(yaw, np.array([0, 0, 1.])); fw = fw - D * (fw @ D); fw /= np.linalg.norm(fw); K = hip + (D * math.cos(al) + fw * math.sin(al)) * l1; F = hip + D * L
            def vers(u, v, w):  # rotation qui porte (u, avant) sur (v, w)
                def base(d, f): d = d / np.linalg.norm(d); f = f - d * (f @ d); f /= np.linalg.norm(f); return np.stack([np.cross(d, f), d, f], 1)
                M = base(v, w) @ base(u, np.array([0, 0, 1.])).T; return mat_q(M)
            W1 = vers(b - a, K - hip, fw); W2 = vers(e - b, F - K, fw); W3 = qm(yaw, euler(po, 0, 0)); q[I['cuisse_' + g]] = qm(qi(q[0]), W1); q[I['jambe_' + g]] = qm(qi(W1), W2); q[I['pied_' + g]] = qm(qi(W2), W3)
            if po > 0: q[I['orteil_' + g]] = euler(-min(po, 45), 0, 0)
    return q, r
def mat_q(M):
    t = np.trace(M)
    if t > 0: s = math.sqrt(t + 1) * 2; return np.array([(M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s, s / 4])
    i = int(np.argmax(np.diag(M))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-9, 1 + M[i, i] - M[j, j] - M[k, k])) * 2; q = np.zeros(4); q[i] = s / 4; q[j] = (M[j, i] + M[i, j]) / s; q[k] = (M[k, i] + M[i, k]) / s; q[3] = (M[k, j] - M[j, k]) / s; return q
EASE = dict(d=lambda t: t * t * (3 - 2 * t), v=lambda t: 1 - (1 - t) ** 3, a=lambda t: t ** 2.4, l=lambda t: t, r=lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2)
RETARD = {'avant': .035, 'main': .06, 'doigts': .07, 'tete': .03, 'cou': .015, 'bassin': -.015, 'colonne': 0, 'torse': .01}
def main_libre(cles, boucle=0, souple=1., base=None):
    """cles : [(t, pose, courbe)] ; les extrémités suivent avec un léger retard pour un mouvement souple."""
    K = []; prec = dict(base or {})
    for c in cles: t, p, e = (*c, 'd')[:3]; prec = {**prec, **p}; K.append((t, *pose_q(prec), EASE[e]))
    if boucle and K[-1][0] > 0: K[-1] = (K[-1][0], K[0][1], K[0][2], K[-1][3])
    T = K[-1][0]; n = max(2, round(T * FPS) + (0 if boucle else 1)); q = np.zeros((n, len(OS), 4)); r = np.zeros((n, 3)); ts = np.array([k[0] for k in K])
    def a(t, j):
        t = t % T if boucle else min(max(t, 0), T); i = min(max(int(np.searchsorted(ts, t, side='right')) - 1, 0), len(K) - 2); u = K[i + 1][3]((t - ts[i]) / max(1e-6, ts[i + 1] - ts[i])); return i, u
    for f in range(n):
        for j, b in enumerate(OS): i, u = a(f / FPS - RETARD.get(b.split('_')[0], 0) * souple, j); q[f, j] = slerp(K[i][1][j], K[i + 1][1][j], np.array(u))
        i, u = a(f / FPS, 0); r[f] = K[i][2] + (K[i + 1][2] - K[i][2]) * u
    return dict(q=q, r=r, boucle=boucle, dur=n / FPS)
def ecrit(C, chemin):
    tete = {}; B = b''; os_ = [[j for j in range(len(OS))]]
    for n, c in C.items():
        q = continu(qn(c['q'])); f = len(q); g = [j for j in range(len(OS)) if np.max(np.abs(q[:, j] - q[0, j])) > 1.5e-3]; fx = [j for j in range(len(OS)) if j not in g]; Q = np.round(q * 32767).astype('<i2'); R = np.round(np.clip(c['r'], -7.9, 7.9) * 4096).astype('<i2'); tete[n] = dict(o=len(B), n=f, b=int(c['boucle']), v=round(float(c.get('vit', 0)), 3), g=g, f=fx, e=c.get('ev', {})); B += R.tobytes() + Q[:, g].tobytes() + Q[0][fx].tobytes(); B += b'\0' * (-len(B) % 4)
    J = json.dumps(dict(os=OS, pere=PERE, fps=FPS, hy=HY, clips=tete), separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); os.makedirs(os.path.dirname(chemin), exist_ok=True); open(chemin, 'wb').write(np.array([len(J)], '<u4').tobytes() + J + B); print(len(C), 'animations', (len(J) + len(B)) // 1024, 'Ko')
